"""Read only browsing behavior."""

import random

class BrowseBookingTasks:
    def list_bookings(self):
        self.booking_client.get_all_bookings()

    def view_booking(self):
        bookings = self.booking_client.get_all_bookings()
        if bookings:
            self.booking_client.get_booking_by_id(random.choice(bookings)["bookingid"])

    def ping(self):
        self.booking_client.health_check()
