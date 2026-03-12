from concurrent import futures

import grpc


class GrpcServer:
    def __init__(self, port: int, max_workers: int = 10):
        self.port = port
        self._server = grpc.server(futures.ThreadPoolExecutor(max_workers=max_workers))

    def add_servicer(self, add_fn, servicer):
        """Register a servicer with the server. Returns self to allow chaining."""
        add_fn(servicer, self._server)
        return self

    def start(self):
        """Start the server and block until terminated."""
        self._server.add_insecure_port(f"[::]:{self.port}")
        self._server.start()
        print(f"Server listening on port {self.port}...")
        self._server.wait_for_termination()
