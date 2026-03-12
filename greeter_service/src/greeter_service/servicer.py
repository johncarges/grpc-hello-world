from greeter_service.api.generated import hello_pb2, hello_pb2_grpc
from greeter_service.greeter import GreeterService


class GreeterServicer(hello_pb2_grpc.GreeterServicer):
    def __init__(self):
        self.service = GreeterService()

    def SayHello(self, request, context):
        message = self.service.say_hello(request.name)
        return hello_pb2.HelloReply(message=message)

    def SayGoodbye(self, request, context):
        message = self.service.say_goodbye(request.name)
        return hello_pb2.GoodbyeReply(message=message)
