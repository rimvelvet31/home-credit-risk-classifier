from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

APP = Path(__file__).parents[1] / "src/credit_risk/app.py"


def click_check_risk(api_url, monkeypatch):
    """Open the officer screen, click the button, and use a fake API and Google."""
    monkeypatch.setenv("API_URL", api_url)
    with (
        patch("requests.post") as post,
        patch("google.oauth2.id_token.fetch_id_token", return_value="fake-token"),
    ):
        post.return_value.json.return_value = {
            "risk": 0.08,
            "recommendation": "Approve",
        }
        screen = AppTest.from_file(APP, default_timeout=30).run()
        screen.button[0].click().run()
    return screen, post.call_args.kwargs["headers"]


def test_screen_shows_risk_and_recommendation(monkeypatch):
    screen, _ = click_check_risk("http://api:8000", monkeypatch)

    assert not screen.exception
    assert screen.metric[0].value == "8%"
    assert screen.markdown[0].value == "Approve"


def test_no_token_on_laptop(monkeypatch):
    _, headers = click_check_risk("http://api:8000", monkeypatch)

    assert headers == {}


def test_token_on_cloud_run(monkeypatch):
    _, headers = click_check_risk("https://api-123.run.app", monkeypatch)

    assert headers == {"Authorization": "Bearer fake-token"}
