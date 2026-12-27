
import math
import statistics


REQUIRED_REPETITIONS = 5
BYTES_PER_MB = 1024 * 1024


def _validate_measurements(values, field_name):
    if not isinstance(values, (list, tuple)):
        raise ValueError(f"{field_name} must be a list or tuple.")

    if len(values) != REQUIRED_REPETITIONS:
        raise ValueError(
            f"{field_name} must contain exactly "
            f"{REQUIRED_REPETITIONS} measurements."
        )

    validated = []

    for value in values:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"{field_name} must contain numeric values.")

        if not math.isfinite(value) or value < 0:
            raise ValueError(
                f"{field_name} cannot contain negative or non-finite values."
            )

        validated.append(value)

    return validated


def summarize_efficiency_measurements(
    execution_times_seconds,
    peak_working_set_bytes,
    python_peak_bytes=None,
):
    """
    Summarize measurements collected by an external execution runner.

    This function does not execute source code.

    Requires exactly five execution-time and OS memory measurements.
    Python allocation measurements are optional.
    """

    times = _validate_measurements(
        execution_times_seconds,
        "execution_times_seconds",
    )

    memory_values = _validate_measurements(
        peak_working_set_bytes,
        "peak_working_set_bytes",
    )

    python_memory_values = None

    if python_peak_bytes is not None:
        python_memory_values = _validate_measurements(
            python_peak_bytes,
            "python_peak_bytes",
        )

    median_time = statistics.median(times)
    median_memory = statistics.median(memory_values)
    maximum_memory = max(memory_values)

    result = {
        "status": "success",
        "repetitions": REQUIRED_REPETITIONS,
        "execution_time": {
            "unit": "seconds",
            "samples": times,
            "median": round(median_time, 6),
            "minimum": round(min(times), 6),
            "maximum": round(max(times), 6),
        },
        "process_memory": {
            "measurement": "peak_working_set",
            "unit": "bytes",
            "samples": memory_values,
            "median_bytes": median_memory,
            "maximum_bytes": maximum_memory,
            "median_mb": round(median_memory / BYTES_PER_MB, 2),
            "maximum_mb": round(maximum_memory / BYTES_PER_MB, 2),
        },
    }

    if python_memory_values is not None:
        python_median = statistics.median(python_memory_values)
        python_maximum = max(python_memory_values)

        result["python_memory"] = {
            "measurement": "tracemalloc_peak",
            "unit": "bytes",
            "samples": python_memory_values,
            "median_bytes": python_median,
            "maximum_bytes": python_maximum,
            "median_mb": round(python_median / BYTES_PER_MB, 2),
            "maximum_mb": round(python_maximum / BYTES_PER_MB, 2),
        }

    return result
