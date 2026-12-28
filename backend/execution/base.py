
from dataclasses import dataclass
from typing import Protocol


@dataclass
class ExecutionMeasurement:
    """Measurements and output from one isolated execution attempt."""

    status: str
    stdout: str
    stderr: str
    exit_code: int | None
    execution_time_seconds: float | None
    peak_working_set_bytes: int | None
    timed_out: bool = False
    measurement_source: str = "unknown"


class ExecutionRunner(Protocol):
    """Contract that every execution backend must implement."""

    def run(
        self,
        source_code: str,
        language: str = "python",
        timeout_seconds: float = 10.0,
    ) -> ExecutionMeasurement:
        """Execute source code and return one measurement."""
        ...
