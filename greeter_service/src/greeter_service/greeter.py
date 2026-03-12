class GreeterService:
    def say_hello(self, name: str) -> str:
        """Return a greeting string for the given name."""
        return f"Hello, {name}!"

    def say_goodbye(self, name: str) -> str:
        """Return a farewell string for the given name."""
        return f"Goodbye, {name}!"
