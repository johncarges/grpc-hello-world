from greeter_service import GreeterClient


class DashboardService:
    def __init__(self):
        self.greeter = GreeterClient(host="localhost", port=50051)

    def display_greeting(self, name: str):
        """Fetch a greeting from greeter_service and display it."""
        greeting = self.greeter.say_hello(name)
        print(f"Dashboard: {greeting}")


if __name__ == "__main__":
    DashboardService().display_greeting("World")
