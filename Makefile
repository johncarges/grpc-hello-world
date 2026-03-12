generate:
	find . -name "buf.gen.yaml" -execdir buf generate \;
	# Fix bare imports in generated grpc files — buf does not support managed mode for Python,
	# so the generated *_grpc.py files use bare `import X_pb2` which fails inside a package.
	# This rewrites them to relative imports (`from . import X_pb2`).
	find . -path "*/api/generated/*_grpc.py" -exec sed -i '' 's/^import \([a-zA-Z0-9_]*_pb2\)/from . import \1/' {} \;

install:
	pip install -e ./grpc_utils
	pip install -e ./greeter_service
	pip install -e ./dashboard_service

install-dev:
	pip install -e ".[dev]"

lint:
	ruff check .

test:
	pytest

run-greeter:
	python greeter_service/src/greeter_service/server.py

run-dashboard:
	python dashboard_service/src/dashboard_service/dashboard.py
