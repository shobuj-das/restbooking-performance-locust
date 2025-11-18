import random
import csv
from locust import HttpUser, SequentialTaskSet, task, between

# Load booking payloads from CSV
try:
    booking_data = []
    with open("bookings.csv", "r") as file:
        reader = csv.DictReader(file)
        booking_data = list(reader)
    print(f"Loaded {len(booking_data)} bookings from CSV")
except Exception as e:
    print(f"Error loading CSV: {e}")
    booking_data = []

def random_booking():
    """Select a random booking from CSV or generate a fallback"""
    if booking_data:
        booking = random.choice(booking_data)
        # Transform CSV data to match API format
        return {
            "firstname": booking["firstname"],
            "lastname": booking["lastname"],
            "totalprice": int(booking["totalprice"]),
            "depositpaid": booking["depositpaid"].lower() == 'true',  # Convert string to boolean
            "bookingdates": {
                "checkin": booking["checkin"],
                "checkout": booking["checkout"]
            },
            "additionalneeds": booking["additionalneeds"]
        }
    return {
        "firstname": f"Test{random.randint(1,1000)}",
        "lastname": f"User{random.randint(1,1000)}",
        "totalprice": random.randint(50, 300),
        "depositpaid": random.choice([True, False]),
        "bookingdates": {
            "checkin": "2025-11-20",
            "checkout": "2025-11-25"
        },
        "additionalneeds": random.choice(["Breakfast", "Lunch", "Dinner", "None"])
    }

class RestfulBookerFlow(SequentialTaskSet):
    def on_start(self):
        """Setup per simulated user"""
        self.booking_payload = random_booking()
        self.booking_id = None
        # Optional: perform login if needed
        self.auth = ("admin", "password123")  # required for DELETE requests

    @task
    def get_all_bookings(self):
        """GET all bookings"""
        with self.client.get("/booking", name="GET /booking", catch_response=True) as response:
            if response.status_code != 200:
                response.failure(f"GET all bookings failed: {response.status_code}")

    @task
    def create_booking(self):
        """POST a new booking"""
        with self.client.post("/booking", json=self.booking_payload, name="POST /booking", catch_response=True) as response:
            if response.status_code == 200:
                self.booking_id = response.json().get("bookingid")
            else:
                response.failure(f"POST booking failed: {response.status_code}")

    @task
    def get_booking_by_id(self):
        """GET booking by ID"""
        if self.booking_id:
            with self.client.get(f"/booking/{self.booking_id}", name="GET /booking/{id}", catch_response=True) as response:
                if response.status_code != 200:
                    response.failure(f"GET booking by ID failed: {response.status_code}")

    @task
    def delete_booking_by_id(self):
        """DELETE booking by ID with authentication"""
        if self.booking_id:
            with self.client.delete(f"/booking/{self.booking_id}", auth=self.auth, name="DELETE /booking/{id}", catch_response=True) as response:
                if response.status_code not in [200, 201, 204]:
                    response.failure(f"DELETE booking failed: {response.status_code}")

class WebsiteUser(HttpUser):
    tasks = [RestfulBookerFlow]
    wait_time = between(1, 3)
    host = "https://restful-booker.herokuapp.com"