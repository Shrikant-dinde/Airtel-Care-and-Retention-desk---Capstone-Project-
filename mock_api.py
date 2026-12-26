# Mock API framework for capstone services
class MockAPI:
    def __init__(self):
        self.base_url = "https://api.mock-airtel-retention.internal/v1"

    def post_action(self, endpoint, payload):
        print(f"[API POST] {self.base_url}/{endpoint} called with payload: {payload}")
        return {"status": "success", "message": "Action processed by gateway"}

if __name__ == "__main__":
    api = MockAPI()
    res = api.post_action("routing", {"ticket_id": "T-900", "priority": "HIGH"})
    print("API Response:", res)
