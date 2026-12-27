
import pytest

from analyzers.efficiency_analyzer import (
    REQUIRED_REPETITIONS,
    summarize_efficiency_measurements,
)


def sample_times():
    return [0.32, 0.36, 0.33, 0.35, 0.34]


def sample_memory():
    return [
        30 * 1024 * 1024,
        32 * 1024 * 1024,
        31 * 1024 * 1024,
        33 * 1024 * 1024,
        32 * 1024 * 1024,
    ]


def test_summarizes_five_execution_runs():
    result = summarize_efficiency_measurements(
        sample_times(),
        sample_memory(),
    )

    assert result["status"] == "success"
    assert result["repetitions"] == 5
    assert result["execution_time"]["median"] == 0.34


def test_reports_minimum_and_maximum_execution_time():
    result = summarize_efficiency_measurements(
        sample_times(),
        sample_memory(),
    )

    assert result["execution_time"]["minimum"] == 0.32
    assert result["execution_time"]["maximum"] == 0.36


def test_reports_peak_process_memory():
    result = summarize_efficiency_measurements(
        sample_times(),
        sample_memory(),
    )

    assert result["process_memory"]["maximum_mb"] == 33.0


def test_reports_median_process_memory():
    result = summarize_efficiency_measurements(
        sample_times(),
        sample_memory(),
    )

    assert result["process_memory"]["median_mb"] == 32.0


def test_reports_python_tracemalloc_measurements():
    python_memory = [10, 20, 30, 40, 50]

    result = summarize_efficiency_measurements(
        sample_times(),
        sample_memory(),
        python_peak_bytes=python_memory,
    )

    assert result["python_memory"]["median_bytes"] == 30
    assert result["python_memory"]["maximum_bytes"] == 50


def test_python_memory_is_optional():
    result = summarize_efficiency_measurements(
        sample_times(),
        sample_memory(),
    )

    assert "python_memory" not in result


def test_rejects_wrong_number_of_execution_runs():
    with pytest.raises(ValueError):
        summarize_efficiency_measurements(
            [0.2, 0.3],
            sample_memory(),
        )


def test_rejects_wrong_number_of_memory_measurements():
    with pytest.raises(ValueError):
        summarize_efficiency_measurements(
            sample_times(),
            [100, 200],
        )


def test_rejects_negative_execution_time():
    with pytest.raises(ValueError):
        summarize_efficiency_measurements(
            [0.1, 0.2, -0.1, 0.3, 0.4],
            sample_memory(),
        )


def test_rejects_non_finite_measurements():
    with pytest.raises(ValueError):
        summarize_efficiency_measurements(
            [0.1, 0.2, float("inf"), 0.3, 0.4],
            sample_memory(),
        )


def test_rejects_boolean_measurements():
    with pytest.raises(ValueError):
        summarize_efficiency_measurements(
            [0.1, 0.2, True, 0.3, 0.4],
            sample_memory(),
        )


def test_rejects_invalid_python_memory_count():
    with pytest.raises(ValueError):
        summarize_efficiency_measurements(
            sample_times(),
            sample_memory(),
            python_peak_bytes=[100, 200],
        )
