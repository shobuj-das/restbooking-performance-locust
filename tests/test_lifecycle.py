from tasks.booking.lifecycle import run_lifecycle


class FakeBookingClient:
    def __init__(self, fail_at=None):
        self.calls = []
        self.fail_at = fail_at

    def _result(self, name, value):
        self.calls.append(name)
        return None if self.fail_at == name else value

    def create_booking(self, booking):
        return self._result("create", {"bookingid": 42, "booking": booking})

    def get_booking_by_id(self, booking_id):
        return self._result("get", {"firstname": "LoadTest"})

    def update_booking(self, booking_id, booking, token):
        return self._result("put", booking)

    def partial_update_booking(self, booking_id, changes, token):
        return self._result("patch", changes)

    def delete_booking(self, booking_id, token):
        return self._result("delete", True)


def test_complete_lifecycle_cleans_up():
    client = FakeBookingClient()
    outstanding = set()
    run_lifecycle(client, "token", outstanding)
    assert client.calls == ["create", "get", "put", "patch", "delete"]
    assert outstanding == set()


def test_failure_still_cleans_up():
    client = FakeBookingClient(fail_at="put")
    outstanding = set()
    run_lifecycle(client, "token", outstanding)
    assert client.calls == ["create", "get", "put", "delete"]
    assert outstanding == set()


def test_failed_delete_remains_available_for_on_stop_retry():
    client = FakeBookingClient(fail_at="delete")
    outstanding = set()
    run_lifecycle(client, "token", outstanding)
    assert outstanding == {42}
