from locust import task, between

from clients.booking_client import BookingClient


class BrowseBookingTask:

    wait_time = between(1, 3)

    def __init__(self, client):
        self.booking_client = BookingClient(client)

    @task
    def get_all_bookings(self):
        self.booking_client.get_all_bookings()