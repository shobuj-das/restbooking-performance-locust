"""Locust entry point. Writes are opt in through WRITE_ENABLED."""

from locust import HttpUser, between, task

from clients.auth_client import AuthClient
from clients.booking_client import BookingClient
from config.settings import settings
from tasks.booking.browse_booking import BrowseBookingTasks
from tasks.booking.lifecycle import run_lifecycle


class BookingReader(BrowseBookingTasks, HttpUser):
    host = settings.base_url
    wait_time = between(1, 3)
    weight = 4
    # Locust does not collect @task methods from plain mixins automatically.
    tasks = {
        BrowseBookingTasks.list_bookings: 4,
        BrowseBookingTasks.view_booking: 3,
        BrowseBookingTasks.ping: 1,
    }

    def on_start(self):
        self.booking_client = BookingClient(self.client)


class BookingWriter(HttpUser):
    abstract = not settings.write_enabled
    host = settings.base_url
    wait_time = between(1, 3)
    weight = 1

    def on_start(self):
        self.booking_client = BookingClient(self.client)
        self.auth_client = AuthClient(self.client)
        self.outstanding_ids = set()
        self.token = None

    @task
    def booking_lifecycle(self):
        # The public playground resets tokens periodically; refresh each journey.
        self.token = self.auth_client.create_token(
            settings.auth_username, settings.auth_password
        )
        if self.token:
            run_lifecycle(self.booking_client, self.token, self.outstanding_ids)

    def on_stop(self):
        if self.outstanding_ids:
            self.token = self.auth_client.create_token(
                settings.auth_username, settings.auth_password
            )
        if self.token:
            for booking_id in tuple(self.outstanding_ids):
                if self.booking_client.delete_booking(booking_id, self.token):
                    self.outstanding_ids.discard(booking_id)
