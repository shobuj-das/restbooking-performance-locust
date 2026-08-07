from clients.base_client import BaseClient
from config.endpoints import EndPoint


class BookingClient(BaseClient):

    def get_all_bookings(self):
        return self.get(
            EndPoint.ALL_BOOKINGS,
            name="GET /booking"
        )

    def get_booking_by_id(self, booking_id):
        return self.get(
            f"{EndPoint.GET_BOOKING_BY_ID}/{booking_id}",
            name="GET /booking/{id}"
        )