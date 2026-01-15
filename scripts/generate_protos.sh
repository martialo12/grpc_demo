#!/bin/bash

# Directory where generated code will be placed
OUT_DIR="src/gateway/grpc_clients"

# Ensure output directory exists
mkdir -p $OUT_DIR

# Generate Python code for all proto files in the protos directory
python -m grpc_tools.protoc \
    -I./protos \
    --python_out=$OUT_DIR \
    --grpc_python_out=$OUT_DIR \
    ./protos/*.proto

# Fix imports in generated files to be relative (optional but often helpful for package structure)
# For now, we'll keep it simple and ensure the OUT_DIR is in the python path or used as a package.

echo "gRPC code generation complete."
