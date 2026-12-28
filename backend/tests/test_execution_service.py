
import pytest

from execution.base import ExecutionMeasurement
from execution.mock_runner import MockExecutionRunner
from execution.execution_service import run_efficiency_benchmark


class FailingRunner:
    def run(self, source_code, language="python", timeout_seconds=10.0):
        return ExecutionMeasurement(
            status="error",
            stdout="",
            stderr="Simulated failure",
            exit_code=1,
            execution_time_seconds=None,
            peak_working_set_bytes=None,
            measurement_source="test",
        )


class TimeoutRunner:
    def run(self, source_code, language="python", timeout_seconds=10.0):
        return ExecutionMeasurement(
            status="timeout",
            stdout="",
            stderr="Execution timed out",
            exit_code=None,
            execution_time_seconds=None,
            peak_working_set_bytes=None,
            timed_out=True,
            measurement_source="test",
        )


class MissingMeasurementRunner:
    def run(self, source_code, language="python", timeout_seconds=10.0):
        return ExecutionMeasurement(
            status="success",
            stdout="OK",
            stderr="",
            exit_code=0,
            execution_time_seconds=None,
            peak_working_set_bytes=1000,
            measurement_source="test",
        )


def test_mock_benchmark_completes_five_runs():
    result = run_efficiency_benchmark(
        MockExecutionRunner(),
        "print('Hello')",
    )

    assert result["status"] == "success"
    assert result["repetitions_completed"] == 5
    assert len(result["runs"]) == 5


def test_mock_benchmark_reports_median_runtime():
    result = run_efficiency_benchmark(
        MockExecutionRunner(),
        "print('Hello')",
    )

    assert result["summary"]["execution_time"]["median"] == 0.25


def test_mock_benchmark_reports_peak_memory():
    result = run_efficiency_benchmark(
        MockExecutionRunner(),
        "print('Hello')",
    )

    assert result["summary"]["process_memory"]["median_mb"] == 32.0


def test_mock_benchmark_preserves_measurement_source():
    result = run_efficiency_benchmark(
        MockExecutionRunner(),
        "print('Hello')",
    )

    assert result["measurement_source"] == "mock"


def test_benchmark_stops_when_execution_fails():
    result = run_efficiency_benchmark(
        FailingRunner(),
        "print('Hello')",
    )

    assert result["status"] == "error"
    assert result["repetitions_completed"] == 1
    assert result["summary"] is None


def test_benchmark_stops_on_timeout():
    result = run_efficiency_benchmark(
        TimeoutRunner(),
        "print('Hello')",
    )

    assert result["status"] == "timeout"
    assert result["repetitions_completed"] == 1
    assert result["summary"] is None


def test_benchmark_rejects_missing_runtime_measurement():
    result = run_efficiency_benchmark(
        MissingMeasurementRunner(),
        "print('Hello')",
    )

    assert result["status"] == "error"
    assert result["summary"] is None


def test_benchmark_rejects_empty_source():
    result = run_efficiency_benchmark(
        MockExecutionRunner(),
        "",
    )

    assert result["status"] == "error"
    assert result["summary"] is None
