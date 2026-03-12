import grpc


class GrpcClient:
    def __init__(self, host: str, port: int):
        self._address = f"{host}:{port}"

    def channel(self):
        """Return an insecure gRPC channel to the configured address."""
        return grpc.insecure_channel(self._address)
