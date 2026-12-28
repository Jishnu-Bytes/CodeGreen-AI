
import pytest

from execution.base import ExecutionMeasurement
from execution.mock_runner import MockExecutionRunner


@pytest.fixture
def runner():
    return MockExecutionRunner()


def test_successful_mock_execution(runner):
    result = runner.run("print('Hello')")

    assert isinstance(result, ExecutionMeasurement)
    assert result.status == "success"
    assert result.exit_code == 0
    assert result.stdout == "Mock execution successful."
    assert result.stderr == ""
    assert result.timed_out is False


def test_mock_measurements_are_explicitly_identified(runner):
    result = runner.run("print('Hello')")

    assert result.measurement_source == "mock"
    assert result.execution_time_seconds == 0.25
    assert result.peak_working_set_bytes == 32 * 1024 * 1024


def test_empty_source_returns_error(runner):
    result = runner.run("")

    assert result.status == "error"
    assert result.exit_code is None
    assert result.execution_time_seconds is None
    assert result.peak_working_set_bytes is None


def test_whitespace_source_returns_error(runner):
    result = runner.run("   ")

    assert result.status == "error"


def test_unsupported_language_returns_not_implemented(runner):
    result = runner.run("print('Hello')", language="java")

    assert result.status == "not_implemented"
    assert result.exit_code is None
    assert result.measurement_source == "mock"


def test_zero_timeout_returns_error(runner):
    result = runner.run("print('Hello')", timeout_seconds=0)

    assert result.status == "error"
    assert result.exit_code is None


def test_negative_timeout_returns_error(runner):
    result = runner.run("print('Hello')", timeout_seconds=-5)

    assert result.status == "error"
    assert result.exit_code is None


def test_mock_does_not_claim_real_execution(runner):
    result = runner.run("print('Hello')")

    assert result.measurement_source != "real"
    assert "Mock" in result.stdout
