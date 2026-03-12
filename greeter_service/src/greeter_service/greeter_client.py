from grpc_utils.client import GrpcClient

from greeter_service.api.generated import hello_pb2, hello_pb2_grpc


class GreeterClient(GrpcClient):
    def say_hello(self, name: str) -> str:
        """Call SayHello on the greeter service and return the response message."""
        with self.channel() as channel:
            stub = hello_pb2_grpc.GreeterStub(channel)
            response = stub.SayHello(hello_pb2.HelloRequest(name=name))
            return response.message

    def say_goodbye(self, name: str) -> str:
        """Call SayGoodbye on the greeter service and return the response message."""
        with self.channel() as channel:
            stub = hello_pb2_grpc.GreeterStub(channel)
            response = stub.SayGoodbye(hello_pb2.GoodbyeRequest(name=name))
            return response.message
