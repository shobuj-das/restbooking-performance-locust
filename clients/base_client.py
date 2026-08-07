from config.settings import BASE_URL

class BaseClient:
    def __init__(self, client):
        self.client = client

    def get(self, endpoint, **kwargs):
        return self.client.get(
            f"{BASE_URL}{endpoint}",
            **kwargs
        )

    def post(self, endpoint, **kwargs):
        return self.client.post(
            f"{BASE_URL}{endpoint}",
            **kwargs
        )
    
    def put(self, endpoint, **kwargs):
            return self.client.put(
                f"{BASE_URL}{endpoint}",
                **kwargs
            )

    def patch(self, endpoint, **kwargs):
            return self.client.patch(
                f"{BASE_URL}{endpoint}",
                **kwargs
            )

    def delete(self, endpoint, **kwargs):
            return self.client.delete(
                f"{BASE_URL}{endpoint}",
                **kwargs
            )
        