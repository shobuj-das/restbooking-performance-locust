from clients.auth_client import AuthClient
from clients.booking_client import BookingClient


class FakeResponse:
    def __init__(self, status, payload=None):
        self.status_code = status
        self.payload = payload
        self.outcome = None

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False

    def json(self):
        if isinstance(self.payload, ValueError):
            raise self.payload
        return self.payload

    def success(self):
        self.outcome = "success"

    def failure(self, reason):
        self.outcome = reason


class FakeSession:
    def __init__(self, response):
        self.response = response
        self.calls = []

    def request(self, method, path, **kwargs):
        self.calls.append((method, path, kwargs))
        return self.response


def test_booking_list_rejects_invalid_response():
    response = FakeResponse(200, [{"id": 1}])
    session = FakeSession(response)
    assert BookingClient(session).get_all_bookings() is None
    assert response.outcome == "Response JSON has an unexpected shape"
    assert session.calls[0][2]["name"] == "GET /booking"


def test_token_rejects_missing_token():
    response = FakeResponse(200, {"reason": "Bad credentials"})
    assert AuthClient(FakeSession(response)).create_token("bad", "bad") is None
    assert response.outcome == "Response JSON has an unexpected shape"


def test_delete_requires_201_and_sends_cookie():
    response = FakeResponse(201)
    session = FakeSession(response)
    assert BookingClient(session).delete_booking(42, "abc") is True
    assert response.outcome == "success"
    assert session.calls[0][1] == "/booking/42"
    assert session.calls[0][2]["headers"] == {"Cookie": "token=abc"}


def test_invalid_json_fails_request():
    response = FakeResponse(200, ValueError("invalid"))
    assert BookingClient(FakeSession(response)).get_all_bookings() is None
    assert response.outcome == "Response is not valid JSON"
