from http import HTTPStatus

import pytest
import math
from models.User import User
import requests

TIMEOUT = 5

@pytest.mark.parametrize("user_id", [1, 6, 12])
def test_user(app_url, user_id):
    res = requests.get(f"{app_url}/api/users/{user_id}")
    assert res.status_code == HTTPStatus.OK

    user = res.json()
    User.model_validate(user)

@pytest.mark.parametrize("size", [5])
def test_expected_obj(app_url, size):
    res = requests.get(f"{app_url}/api/users?page=1&size={size}", timeout=TIMEOUT)
    assert res.status_code == HTTPStatus.OK
    body = res.json()

    assert body['size'] == size

@pytest.mark.parametrize("size", [5, 20])
def test_expected_pages(app_url,size):
    res = requests.get(f"{app_url}/api/users?page=1&size={size}", timeout=TIMEOUT)
    assert res.status_code == HTTPStatus.OK
    body = res.json()

    expected_pages = math.ceil(body["total"] / body["size"])
    assert body["pages"] == expected_pages

@pytest.mark.parametrize("size", [5])
def test_dif_items(app_url,size):
    res1 = requests.get(f"{app_url}/api/users?page=1&size={size}", timeout=TIMEOUT)
    res2 = requests.get(f"{app_url}/api/users?page=2&size={size}", timeout=TIMEOUT)
    assert res1.status_code == res2.status_code == HTTPStatus.OK

    body1 = res1.json()
    body2 = res2.json()

    ids1 = [u["id"] for u in body1["items"]]
    ids2 = [u["id"] for u in body2["items"]]

    assert body1["total"] >= 10
    assert ids1 != ids2
    assert set(ids1).isdisjoint(ids2)
    assert len(ids1) == len(ids2) == size

@pytest.mark.parametrize("user_id", [13])
def test_nonexists_values(app_url, user_id):
    res = requests.get(f"{app_url}/api/users/{user_id}")
    assert res.status_code == HTTPStatus.NOT_FOUND

@pytest.mark.parametrize("user_id", [-1, 0, 'aaa'])
def test_user_invalid_values(app_url, user_id):
    res = requests.get(f"{app_url}/api/users/{user_id}", timeout=TIMEOUT)
    assert res.status_code == HTTPStatus.UNPROCESSABLE_ENTITY

    body = res.json()
    if res.status_code == HTTPStatus.OK:
        # на всякий случай — вдруг параметризация изменится
        User.model_validate(body)
    else:
        # универсальная проверка формата ошибки: либо стандартный, либо твой кастомный
        assert isinstance(body, dict)
        assert "detail" in body or body.get("error") == "invalid_path_parameter"

@pytest.fixture()
def data_users(app_url):
    res = requests.get(f"{app_url}/api/users", timeout=TIMEOUT)
    assert res.status_code == HTTPStatus.OK
    return res.json()

# def test_no_duplicates(data_users):
#     users_ids = [user['id'] for user in data_users]
#     assert len(users_ids) == len(set(users_ids))