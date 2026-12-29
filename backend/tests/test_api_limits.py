from fastapi.testclient import TestClient

from main import app

client = TestClient(app, raise_server_exceptions=False)

MAX_EXPECTED_CODE_SIZE = 2 * 1024 * 1024


def test_analyze_rejects_oversized_code():
    code = " " * (MAX_EXPECTED_CODE_SIZE + 1)

    response = client.post(
        "/analyze",
        json={"code": code, "language": "python"},
    )

    assert response.status_code == 413


def test_runtime_check_rejects_oversized_code():
    code = " " * (MAX_EXPECTED_CODE_SIZE + 1)

    response = client.post(
        "/runtime-check",
        json={"code": code, "language": "python"},
    )

    assert response.status_code == 413


def test_optimize_rejects_oversized_code():
    code = " " * (MAX_EXPECTED_CODE_SIZE + 1)

    response = client.post(
        "/optimize",
        json={"code": code, "language": "python"},
    )

    assert response.status_code == 413


def test_auto_fix_rejects_oversized_code():
    code = " " * (MAX_EXPECTED_CODE_SIZE + 1)

    response = client.post(
        "/auto-fix",
        json={"code": code, "language": "python"},
    )

    assert response.status_code == 413