"""Wrapper for <Tool Name>.

This subclasses ToolWrapper from archpipe.tool.base. The base class is built
in Phase 2; this file is a placeholder showing the expected shape.

When you copy this template:
  1. Replace the class name.
  2. Implement each abstract method.
  3. Move tool-specific parsing to parser.py.
  4. Move the summary template to summary.j2.
"""

from __future__ import annotations

# Phase 2 will provide:
# from archpipe.tool.base import ToolWrapper, RawOutput, Results, ArtifactSet, InputSet


class ReplaceWrapper:  # ReplaceWrapper(ToolWrapper) once SDK exists
    """Wraps the REPLACE tool for ArchPipe.

    See SKILL.md for tool-specific guidance.
    """

    name = "REPLACE"

    def prepare_inputs(self, config):  # -> InputSet
        """Validate config, collect inputs, hash them."""
        raise NotImplementedError

    def run(self, inputs):  # -> RawOutput
        """Invoke the tool. Capture stdout, stderr, exit code, raw output paths."""
        raise NotImplementedError

    def parse_outputs(self, raw):  # -> Results
        """Parse raw output into the canonical results.csv format."""
        from .parser import parse
        return parse(raw)

    def generate_summary(self, raw, results) -> str:
        """Produce summary.md (≤300 words). Default impl uses Tier-1 agent + summary.j2."""
        raise NotImplementedError

    def collect_artifacts(self, raw):  # -> ArtifactSet
        """Identify which outputs are artifacts (kept) vs. ephemeral (discarded)."""
        raise NotImplementedError
