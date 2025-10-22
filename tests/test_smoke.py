from http import HTTPStatus
import pytest
import requests
from models.User import User
from models.AppStatus import AppStatus

TIMEOUT = 5
@pytest.mark.smoke
def test_root_health(app_url):
    r = requests.get(f"{app_url}/", timeout=TIMEOUT)
    assert r.status_code == HTTPStatus.OK
    assert r.headers.get("content-Type", "").startswith("application/json")
    body = r.json()
    assert body.get("message") == "Hello"
    assert "version" in body

@pytest.mark.smoke
def test_status_schema(app_url):
    r = requests.get(f"{app_url}/status", timeout=TIMEOUT)
    assert r.status_code == HTTPStatus.OK
    AppStatus.model_validate(r.json())

@pytest.mark.smoke
def test_list_schema(app_url):
    r = requests.get(f"{app_url}/api/users", timeout=TIMEOUT)
    assert r.status_code == HTTPStatus.OK
    assert r.headers.get("content-Type", "").startswith("application/json")
    data = r.json()
    assert isinstance(data, list)
    if data:
        User.model_validate(data[0])