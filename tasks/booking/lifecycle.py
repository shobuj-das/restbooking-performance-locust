"""One complete, isolated booking journey per task invocation."""

from datetime import date, timedelta
from uuid import uuid4


def new_booking():
    checkin = date.today() + timedelta(days=30)
    return {
        "firstname": "LoadTest",
        "lastname": uuid4().hex[:12],
        "totalprice": 100,
        "depositpaid": True,
        "bookingdates": {
            "checkin": checkin.isoformat(),
            "checkout": (checkin + timedelta(days=2)).isoformat(),
        },
        "additionalneeds": "Breakfast",
    }


def run_lifecycle(booking_client, token, outstanding_ids):
    booking = new_booking()
    created = booking_client.create_booking(booking)
    if not created:
        return
    booking_id = created["bookingid"]
    outstanding_ids.add(booking_id)
    try:
        if not booking_client.get_booking_by_id(booking_id):
            return
        updated = {**booking, "totalprice": 125}
        if not booking_client.update_booking(booking_id, updated, token):
            return
        if not booking_client.partial_update_booking(
            booking_id, {"additionalneeds": "Late checkout"}, token
        ):
            return
    finally:
        if booking_client.delete_booking(booking_id, token):
            outstanding_ids.discard(booking_id)
