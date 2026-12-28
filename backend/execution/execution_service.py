
import math

from execution.base import ExecutionMeasurement, ExecutionRunner
from analyzers.efficiency_analyzer import (
    REQUIRED_REPETITIONS,
    summarize_efficiency_measurements,
)


def _valid_measurement(value):
    """Check that a measurement is a finite, non-negative number."""
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(value)
        and value >= 0
    )


def run_efficiency_benchmark(
    runner: ExecutionRunner,
    source_code: str,
    language: str = "python",
    timeout_seconds: float = 10.0,
):
    """
    Run a source-code benchmark through an execution backend.

    This service does not execute source code itself.
    """

    measurements = []
    execution_times = []
    peak_memory_values = []
    measurement_sources = []
    runs = []

    for run_number in range(1, REQUIRED_REPETITIONS + 1):
        try:
            result = runner.run(
                source_code=source_code,
                language=language,
                timeout_seconds=timeout_seconds,
            )
        except Exception as exc:
            return {
                "status": "error",
                "message": f"Execution runner failed: {type(exc).__name__}",
                "repetitions_completed": len(runs),
                "runs": runs,
                "summary": None,
            }

        if not isinstance(result, ExecutionMeasurement):
            return {
                "status": "error",
                "message": "Runner returned an invalid measurement object.",
                "repetitions_completed": len(runs),
                "runs": runs,
                "summary": None,
            }

        run_data = {
            "run": run_number,
            "status": result.status,
            "exit_code": result.exit_code,
            "timed_out": result.timed_out,
            "execution_time_seconds": result.execution_time_seconds,
            "peak_working_set_bytes": result.peak_working_set_bytes,
            "measurement_source": result.measurement_source,
            "stdout": result.stdout,
            "stderr": result.stderr,
        }

        runs.append(run_data)

        if result.timed_out or result.status != "success":
            return {
                "status": "timeout" if result.timed_out else "error",
                "message": "Benchmark stopped because an execution did not succeed.",
                "repetitions_completed": len(runs),
                "runs": runs,
                "summary": None,
            }

        if not _valid_measurement(result.execution_time_seconds):
            return {
                "status": "error",
                "message": "Runner returned an invalid execution-time measurement.",
                "repetitions_completed": len(runs),
                "runs": runs,
                "summary": None,
            }

        if not _valid_measurement(result.peak_working_set_bytes):
            return {
                "status": "error",
                "message": "Runner returned an invalid peak-memory measurement.",
                "repetitions_completed": len(runs),
                "runs": runs,
                "summary": None,
            }

        if not isinstance(result.measurement_source, str) or not result.measurement_source.strip():
            return {
                "status": "error",
                "message": "Runner did not identify its measurement source.",
                "repetitions_completed": len(runs),
                "runs": runs,
                "summary": None,
            }

        execution_times.append(result.execution_time_seconds)
        peak_memory_values.append(result.peak_working_set_bytes)
        measurement_sources.append(result.measurement_source)

    if len(set(measurement_sources)) != 1:
        return {
            "status": "error",
            "message": "Measurement sources differed between benchmark runs.",
            "repetitions_completed": len(runs),
            "runs": runs,
            "summary": None,
        }

    summary = summarize_efficiency_measurements(
        execution_times_seconds=execution_times,
        peak_working_set_bytes=peak_memory_values,
    )

    return {
        "status": "success",
        "message": "Efficiency benchmark completed.",
        "repetitions_completed": REQUIRED_REPETITIONS,
        "measurement_source": measurement_sources[0],
        "runs": runs,
        "summary": summary,
    }
