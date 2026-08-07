from locust import HttpUser, task, between

from clients.booking_client import BookingClient
from config.settings import BASE_URL


class BookingUser(HttpUser):

    host = BASE_URL

    wait_time = between(1, 3)

    def on_start(self):
        self.booking_client = BookingClient(self.client)

    @task
    def get_all_bookings(self):
        self.booking_client.get_all_bookings()