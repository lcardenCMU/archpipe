# ADR-002: Filesystem Layout

**Status:** Accepted
**Date:** 2026-05-05

## Context

The filesystem layout determines where the user's projects live, where ArchPipe's tools live, where artifacts and runtime state are stored, and what is shared between the host and the container. It directly affects user ergonomics (can the architect use their own editor?), security (can the agent escape its sandbox?), portability (can projects move between machines?), and reproducibility (is system state contained?).

## Decision

ArchPipe uses a **hybrid bind-mount + named-volume layout**, with the user's project workspace bind-mounted from the host (so the architect can use their own editor) and all system state in named Docker volumes (so the system is contained and portable). The user's host config directory is **never** mounted into the container.

### Host Layout

```
~/archpipe/
  projects/
    <project-name>/                # bind-mounted into container at /work
      src/                         # user's RTL, configs, scripts
      configs/<tool>/              # per-tool config overrides
      runs/<run-id>/               # handoff directories
        manifest.json
        inputs/
        outputs/
        results.csv
        summary.md
        artifacts/
      artifacts/                   # per-project artifact pointers
      sessions/                    # session reports (mirror of GitHub issues)
      .archpipe/                   # project metadata (state.db, cache)
  config/                          # API keys, prefs — NOT mounted
                                   # secrets injected as env vars at start
```

### Container Internal Layout

```
/opt/archpipe/                     # baked into image, read-only at runtime
  tools/<tool-name>/               # per-tool sealed packages (see ADR-003)
  archpipe/                        # the orchestration code

/work/                             # bind-mounted from host:
                                   #   ~/archpipe/projects/<current-project>/
                                   # NOT the entire projects/ directory

/var/archpipe/artifacts/           # named volume: artifact store
/var/archpipe/scratch/             # named volume: agent scratch (survives restart)
/var/archpipe/state/               # named volume: runtime state, MLflow DB, etc.
```

### Key Properties

- **Project-scoped bind-mount.** Only the *current* project is mounted, not the whole `projects/` directory. An agent confused about which project it's working on cannot trash a sibling project.
- **No home directory access.** The container cannot read `~`, `~/.ssh`, `~/.gitconfig`, or any host file outside `~/archpipe/projects/<current>/`.
- **No host config mount.** `~/archpipe/config/` is never bind-mounted. API keys enter the container only as environment variables, set by the launcher script reading from the host's secret store.
- **System state in volumes.** Artifacts, scratch, and runtime state are in Docker named volumes — portable across machines via `docker volume export`, isolated from the host filesystem, owned by Docker.
- **Tools read-only at runtime.** `/opt/archpipe/` is baked into the image and mounted read-only inside the container. Agents cannot modify tool installations.

## Rationale

**Why bind-mount the project workspace:** Architects use their own editors (VSCode, Vim, Emacs). Forcing project files into Docker volumes would require either installing the architect's editor inside the container (slow, awkward) or shuttling files in and out (constant friction). Bind-mounting makes "edit a Chisel file in my normal editor" just work.

**Why volume the rest:** Artifacts, scratch, and state are system state, not user-editable content. Volumes give us portability without coupling to host filesystem semantics, and they make `docker volume rm` a clean reset.

**Why project-scoped, not projects-root:** This is the key security property. If the bind-mount were the whole `projects/` directory, an agent confused about its working project could write into sibling projects. With per-project mounting, the blast radius of any agent error is exactly one project. Other projects literally do not exist from inside the container.

**Why no host config mount:** Secrets must not enter the container as files. If they did, an agent could read them, log them, or accidentally commit them. Environment-variable injection means the secrets exist in process memory only, never on disk inside the container.

## Consequences

**Positive:**
- Architects keep their editors, git workflow, and shell habits on the host.
- Per-project blast radius for agent errors.
- System state is portable and resettable.
- Secrets never touch the container filesystem.

**Negative:**
- Bind-mount UID-mismatch problems are possible. Mitigation: launcher script aligns the in-container `archpipe-agent` user's UID with the host user's UID.
- Cross-platform bind-mount semantics differ slightly (Linux native, macOS via VM, Windows via WSL). Mitigation: tested on Linux primary, macOS as supported, Windows documented as best-effort.
- Per-project bind-mounting means the launcher must know which project before starting the container. Mitigation: `archpipe shell --project <name>` makes this explicit.

## Alternatives Considered

- **Mount the entire `projects/` directory.** Simpler launcher, but loses per-project blast-radius isolation. Rejected on security grounds.
- **Volume-only, no bind-mount.** Cleaner Docker isolation, but breaks the architect's editor workflow. Rejected on UX grounds.
- **Volume primary with `archpipe sync` to extract for editing.** Adds friction every time the architect wants to edit. Rejected.
- **Mount `~/archpipe/` whole, including config/.** Convenient but exposes secrets. Rejected on security grounds.

## Open Questions Deferred

- Whether to support project workspaces outside `~/archpipe/projects/`. Defer to user feedback; v1.0 enforces the canonical location.
- Whether to support multiple simultaneous project sessions (one container per project). Defer; v1.0 is one project at a time.
- Volume backup and restore tooling. Defer to v1.1.
