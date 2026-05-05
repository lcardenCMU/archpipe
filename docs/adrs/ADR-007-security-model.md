# ADR-007: Security Model

**Status:** Accepted
**Date:** 2026-05-05

## Context

ArchPipe runs AI agents with broad permissions inside a container. This is intentional: agents need to read project files, run tools, write artifacts, and commit changes. The security model defines the boundaries of that broad permission — what an agent (whether confused, compromised, or simply careless) can and cannot do.

The threat model is calibrated for **academic research use**, not for industrial users with proprietary IP. The latter need stricter isolation and is out of scope for v1.0.

## Decision

The container is the trust boundary. Inside the container, agents operate with broad permissions; the container's design ensures errors stay contained.

### Filesystem Boundary

- **Project-scoped bind-mount.** Only the current project (`~/archpipe/projects/<current>/`) is mounted into the container. The host home directory, dotfiles, SSH keys, and `~/archpipe/config/` are not mounted.
- **Read-only tools.** `/opt/archpipe/` is mounted read-only inside the container.
- **Volume isolation.** Artifacts, scratch, and runtime state live in named Docker volumes, isolated from the host filesystem.

The agent's blast radius is one project. It cannot escape into other projects, the user's home directory, or the system filesystem.

### Network Boundary

- **N-2 proxy with allow-list.** All outbound network traffic from the container goes through an HTTP proxy enforcing a user-editable allow-list.
- **Default allow-list (v1.0):**
  - `api.anthropic.com` (Claude Code)
  - `localhost:11434` (Ollama, in-container)
  - User's git host (configurable; default `github.com`)
  - PyPI mirrors (`pypi.org`, `files.pythonhosted.org`)
  - apt mirrors (only if runtime apt fetches happen; we try to avoid)
- **User extension.** The architect adds entries to `~/archpipe/config/allowlist.yaml`. Changes take effect on next session start without rebuilding.
- **Agent awareness.** When the agent's request is denied, it sees a clear denial in the proxy log and can request an allow-list addition: "I need to fetch from `arxiv.org`; please add it to your allow-list."
- **Logging.** The proxy logs every external request. Logs go to the run's `outputs/proxy.log`.

The proxy is lightweight (a small Python or Go process). Per-request overhead is sub-millisecond.

### Secret Boundary

The threat model treats secrets as the architect's responsibility, not the pipeline's:

- **Env-var injection.** API keys and other credentials are passed to the container as environment variables at startup, set by the launcher reading from the host's secret store (`~/archpipe/config/secrets.env` with `chmod 600`, or platform keychain integration in the future).
- **No secret files.** Secrets are never written to disk inside the container.
- **No isolation from the agent.** The agent can read env vars; we do not pretend otherwise.
- **Pre-push hook.** A git pre-push hook scans for known secret patterns (Anthropic API keys, AWS keys, common token formats) and blocks pushes that match. The architect documents what to do if false positives.
- **User responsibility.** The architect is responsible for not committing secrets. The pipeline provides hooks and pattern checks to help, but no guarantees.

### Privilege Boundary

- **Non-root inside container.** The agent runs as user `archpipe-agent`, not root. UID is aligned with the host user's UID (avoids bind-mount permission issues).
- **Tool tree read-only.** `/opt/archpipe/tools/` is read-only; agents cannot tamper with tool installations.
- **Project workspace writable.** `/work/` is writable. Agents can write freely there.
- **Scratch and state writable.** Volumes for scratch and state are writable.

### Supply-Chain Boundary

- **SHA-pinning.** Every vendored tool is pinned to a specific commit SHA. Every Python package has `==<version>` and a hash. The base image is pulled by digest, not tag.
- **Reproducible builds.** Same Dockerfile + same pins = same image hash. Image digests are published with each release.
- **Tool isolation in image.** Tools are at known per-tool paths. Agent scope limits PATH, so a compromised gem5 cannot touch OpenROAD's binaries during an agent session.

### Permission Flag Policy

- ArchPipe uses Claude Code with `--dangerously-skip-permissions` opportunistically. The flag is a convenience that removes interactive prompts.
- The flag's safety depends entirely on the boundaries above (project-scoped bind-mount, network allow-list, non-root user). It is not, by itself, a security mechanism.
- If using the flag turns out to be impractical (Claude Code behavior changes, user preference, etc.), ArchPipe operates without it. Nothing critical depends on it.

## Rationale

The model is calibrated to the actual threats academics face:

- **Most likely:** an agent makes a mistake and writes the wrong file. Mitigation: project-scoped bind-mount means the blast radius is one project, and git commits are recoverable.
- **Real but rarer:** a compromised agent (e.g., prompt injection) attempts data exfiltration. Mitigation: network allow-list blocks unauthorized destinations; proxy logs surface attempts.
- **Considered out-of-scope for v1.0:** sophisticated attackers, industrial-IP exfiltration, supply-chain attacks at the level of state actors. These need stricter isolation than v1.0 provides.

The secret boundary is deliberately permissive. Engineering against malicious agent exfiltration of API keys would add friction without real protection — if the agent has shell access, hiding secrets in clever ways doesn't actually prevent exfiltration. The honest answer is "use disposable keys, rotate often, don't put production secrets in research environments."

## Consequences

**Positive:**
- Agents can be productive with minimal user friction.
- Project blast radius is bounded.
- Network egress is auditable.
- Supply-chain integrity is enforced.

**Negative:**
- Industrial users need a stricter profile, not provided in v1.0. Mitigation: documented as a v1.1+ feature.
- The proxy is operational complexity. Mitigation: lightweight implementation, sub-millisecond overhead.
- Pre-push secret scanning has false-positive potential. Mitigation: documented bypass procedure for legitimate cases.

## Alternatives Considered

- **No container.** Lower friction, but loses the boundary that makes broad agent permissions safe. Rejected.
- **Per-call network access only.** Most restrictive, but breaks Claude Code's persistent session model. Rejected.
- **Encrypted secret store inside container.** Pretends to isolate secrets from the agent; doesn't actually work. Rejected.
- **Two security profiles (research and industrial) for v1.0.** Doubles the testing surface. Defer to v1.1.

## Open Questions Deferred

- Industrial-grade hardening profile. v1.1+.
- Multi-user deployment authentication and key management. v1.1+.
- Auditable agent-action log for compliance scenarios. Defer.
