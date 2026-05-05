"""Output parser for <Tool Name>.

Reads the tool's raw output (logs, stat dumps, etc.) and produces
schema-conforming rows for results.csv.

Tests: tests/test_wrapper.py exercises this with fixtures from tests/fixtures/
and validates against tests/expected/.
"""

from __future__ import annotations


def parse(raw):
    """Convert raw tool output into structured results.

    Args:
        raw: RawOutput from the tool's run.

    Returns:
        Results object whose rows conform to config/schemas/results.schema.json.
    """
    raise NotImplementedError("Implement when wrapping a real tool.")
