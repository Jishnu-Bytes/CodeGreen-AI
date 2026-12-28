
from execution.base import ExecutionMeasurement


class MockExecutionRunner:
    """
    Simulates execution results for testing the execution pipeline.

    Does not execute source code or collect real measurements.
    """

    def run(
        self,
        source_code: str,
        language: str = "python",
        timeout_seconds: float = 10.0,
    ) -> ExecutionMeasurement:

        if not isinstance(source_code, str) or not source_code.strip():
            return ExecutionMeasurement(
                status="error",
                stdout="",
                stderr="Source code cannot be empty.",
                exit_code=None,
                execution_time_seconds=None,
                peak_working_set_bytes=None,
                measurement_source="mock",
            )

        if language.lower() != "python":
            return ExecutionMeasurement(
                status="not_implemented",
                stdout="",
                stderr=f"Unsupported language: {language}",
                exit_code=None,
                execution_time_seconds=None,
                peak_working_set_bytes=None,
                measurement_source="mock",
            )

        if timeout_seconds <= 0:
            return ExecutionMeasurement(
                status="error",
                stdout="",
                stderr="Timeout must be greater than zero.",
                exit_code=None,
                execution_time_seconds=None,
                peak_working_set_bytes=None,
                measurement_source="mock",
            )

        return ExecutionMeasurement(
            status="success",
            stdout="Mock execution successful.",
            stderr="",
            exit_code=0,
            execution_time_seconds=0.25,
            peak_working_set_bytes=32 * 1024 * 1024,
            timed_out=False,
            measurement_source="mock",
        )
