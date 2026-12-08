"""Restful Booker operations and their response contracts."""

from clients.base_client import BaseClient
from config.endpoints import EndPoint


def _is_booking(value):
    return (
        isinstance(value, dict)
        and isinstance(value.get("firstname"), str)
        and isinstance(value.get("lastname"), str)
        and isinstance(value.get("bookingdates"), dict)
        and isinstance(value["bookingdates"].get("checkin"), str)
        and isinstance(value["bookingdates"].get("checkout"), str)
    )


class BookingClient(BaseClient):
    def health_check(self):
        return self.request("GET", EndPoint.PING, name="GET /ping", status=201, parse_json=False)

    def get_all_bookings(self):
        return self.request(
            "GET", EndPoint.BOOKINGS, name="GET /booking",
            validate=lambda data: isinstance(data, list)
            and all(isinstance(item, dict) and isinstance(item.get("bookingid"), int) for item in data),
        )

    def get_booking_by_id(self, booking_id):
        return self.request(
            "GET", f"{EndPoint.BOOKINGS}/{booking_id}",
            name="GET /booking/{id}", validate=_is_booking,
        )

    def create_booking(self, booking):
        return self.request(
            "POST", EndPoint.BOOKINGS, name="POST /booking", json=booking,
            validate=lambda data: isinstance(data, dict)
            and isinstance(data.get("bookingid"), int)
            and _is_booking(data.get("booking")),
        )

    def update_booking(self, booking_id, booking, token):
        return self.request(
            "PUT", f"{EndPoint.BOOKINGS}/{booking_id}", name="PUT /booking/{id}",
            json=booking, headers={"Cookie": f"token={token}"}, validate=_is_booking,
        )

    def partial_update_booking(self, booking_id, changes, token):
        return self.request(
            "PATCH", f"{EndPoint.BOOKINGS}/{booking_id}", name="PATCH /booking/{id}",
            json=changes, headers={"Cookie": f"token={token}"}, validate=_is_booking,
        )

    def delete_booking(self, booking_id, token):
        return self.request(
            "DELETE", f"{EndPoint.BOOKINGS}/{booking_id}", name="DELETE /booking/{id}",
            status=201, parse_json=False, headers={"Cookie": f"token={token}"},
        )
