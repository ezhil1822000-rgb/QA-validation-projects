import pytest
from src.api_validator import check_get_endpoint, check_bearer_auth

def test_check_get_endpoint_200_ok():
    actual= check_get_endpoint("https://httpbin.org/get", timeout=5)
    assert actual["ok"] is True
    assert actual["status_code"]==200
    assert actual["timed_out"] is False
    assert actual["data"] is not None

@pytest.mark.parametrize("status_code",[400,401,403,404,500])
def test_check_get_endpoint_non_200(status_code):
    actual= check_get_endpoint(f"https://httpbin.org/status/{status_code}",timeout=5)
    assert actual["ok"] is False
    assert actual["status_code"]==status_code
    assert actual["timed_out"] is False
    assert actual["data"] is None   

def test_check_get_endpoint_timeout():
    actual=check_get_endpoint("https://httpbin.org/delay/3",timeout=1)
    assert actual["ok"] is False
    assert actual["status_code"] is None
    assert actual["timed_out"] is True
    assert actual["data"] is None   

def test_check_bearer_auth_missing_token_raises(monkeypatch):
    monkeypatch.delenv("QA_API_TOKEN", raising=False)
    with pytest.raises(ValueError):
        check_bearer_auth("https://httpbin.org/bearer", timeout=5)
def test_check_bearer_auth_white_space_token_raises(monkeypatch):
    monkeypatch.setenv("QA_API_TOKEN", "  ")
    with pytest.raises(ValueError):
        check_bearer_auth("https://httpbin.org/bearer", timeout=5)
    

def test_check_bearer_auth_status_200_and_401(monkeypatch):
    monkeypatch.setenv("QA_API_TOKEN", "pytest-dummy-token")
    resp1=check_bearer_auth("https://httpbin.org/bearer", timeout=5) 
    assert resp1["ok"] is True
    assert resp1["status_code"] == 200 
    assert resp1["timed_out"] is False

    resp2=check_bearer_auth("https://httpbin.org/status/401", timeout=5) 
    assert resp2["ok"] is False
    assert resp2["status_code"] == 401 
    assert resp2["timed_out"] is False
    assert resp2["data"] is None