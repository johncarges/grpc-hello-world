from grpc_utils.server import GrpcServer

from greeter_service.api.generated import hello_pb2_grpc
from greeter_service.servicer import GreeterServicer


def serve():
    """Start the gRPC server and listen for incoming requests."""
    GrpcServer(port=50051) \
        .add_servicer(hello_pb2_grpc.add_GreeterServicer_to_server, GreeterServicer()) \
        .start()


if __name__ == "__main__":
    serve()
