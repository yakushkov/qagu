import os

from dotenv import  load_dotenv
import pytest

load_dotenv(override=True)

@pytest.fixture(scope="session")
def app_url() -> str:
    url = os.getenv("APP_URL", "").strip()
    assert url, "Не найден URL"
    return  url.rstrip("/")
