# gRPC Hello World

A reference project for setting up gRPC services in Python. Not a real application —
the purpose is to document the key decisions and setup required when creating a new
gRPC service or migrating a REST service to gRPC.

---

## 1. Define the contract first

Every gRPC service starts with a `.proto` file. This is the source of truth for the
service's API — it defines what can be called (RPCs) and the shape of the data
(messages). Both the server and client generate their code from the same proto, which
is what guarantees they agree on the wire format.

See: `greeter_service/src/greeter_service/api/proto/hello.proto`

Key decisions in the proto:
- **RPC type** — we used unary (one request, one response). gRPC also supports server
  streaming, client streaming, and bidirectional streaming. This is decided per-RPC in
  the proto file and has significant implications for your client and server implementation.
- **Package name** — the `package` directive namespaces your messages to avoid collisions
  across services.
- **Message design** — each RPC has its own request and response message type, even if
  they share fields. This lets them evolve independently.

---

## 2. Generate the code

The proto file is compiled into Python by a code generator. The output is two files:

- `hello_pb2.py` — message classes (serialization/deserialization)
- `hello_pb2_grpc.py` — the server base class and client stub

These are committed to the repo so any developer can run the service without needing
to regenerate. Regenerate only when the proto changes.

```bash
make generate
```

**Toolchain choice — buf vs grpcio-tools:**

`buf` is the modern standard and handles linting, breaking change detection, and
generation. However, buf's Python support has a known limitation: managed mode (which
handles import paths automatically) does not support Python. This means generated
`*_grpc.py` files use bare imports that break when the files live inside a Python
package. `make generate` applies a post-generation fix for this automatically.

See: `greeter_service/src/greeter_service/api/buf.gen.yaml` and the `generate` target
in `Makefile`.

---

## 3. Separate your layers

A gRPC service has three distinct layers. Keeping them separate makes the business
logic testable and independent of the transport.

```
proto/generated code       — the contract (do not edit)
servicer.py                — gRPC adapter, like a controller in REST
                             receives gRPC request types, calls business logic,
                             returns gRPC response types
greeter.py                 — pure business logic, no gRPC imports
```

The servicer subclasses the generated `GreeterServicer` base class and overrides each
RPC method. It is the only layer that knows about gRPC types.

See: `greeter_service/src/greeter_service/servicer.py`

---

## 4. Package your service

Each service is an installable Python package with its own `pyproject.toml`. Use the
`src` layout — it prevents setuptools from misidentifying loose Python files as
top-level packages.

```
greeter_service/
├── pyproject.toml        # declares dependencies: grpc_utils, grpcio, protobuf
└── src/greeter_service/
    ├── __init__.py       # public API — exports only what consumers should use
    └── ...
```

**Expose a client SDK.** Package a `GreeterClient` class with the service and export
it from `__init__.py`. Consumers import it directly without needing to know anything
about gRPC, channels, or pb2 types:

```python
from greeter_service import GreeterClient

client = GreeterClient(host="localhost", port=50051)
client.say_hello("World")
```

See: `greeter_service/src/greeter_service/greeter_client.py` and `__init__.py`

---

## 5. Wire up the server

The server entry point needs three things:

```python
# 1. A thread pool — gRPC handles concurrent requests via threads
server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))

# 2. Register your servicer — connects your implementation to the server
hello_pb2_grpc.add_GreeterServicer_to_server(GreeterServicer(), server)

# 3. Bind to a port and start
server.add_insecure_port("[::]:50051")
server.start()
```

`grpc_utils/` wraps this boilerplate in `GrpcServer` so adding a new service is one call:

```python
GrpcServer(port=50051)
    .add_servicer(hello_pb2_grpc.add_GreeterServicer_to_server, GreeterServicer())
    .start()
```

See: `grpc_utils/src/grpc_utils/server.py` and `greeter_service/src/greeter_service/server.py`

---

## 6. What we didn't implement (but you'll need in production)

**TLS / secure channels**

We used `insecure_port` and `insecure_channel` throughout. In production, both the
server and client need SSL credentials configured. On the server:

```python
server.add_secure_port("[::]:50051", grpc.ssl_server_credentials(...))
```

On the client:
```python
grpc.secure_channel("host:50051", grpc.ssl_channel_credentials())
```

**Interceptors**

gRPC's equivalent of middleware. The place to put auth token validation, logging, and
metrics. Registered on the server at startup, and optionally on the client channel.

**Timeouts and retry policy**

gRPC has its own timeout model. Clients should set deadlines on calls, and channels
can be configured with retry policies for transient failures. These are passed as
channel options or per-call metadata.

**Thread pool tuning**

`max_workers=10` is a placeholder. The right value depends on your expected concurrency
and whether your handlers are CPU-bound or I/O-bound. For async workloads, consider
`grpc.aio` (asyncio-based gRPC) instead of the threaded model.
