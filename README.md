# gRPC + FastAPI Demo Project

This project demonstrates a real-world microservices scenario where a **Gateway Service (FastAPI)** communicates with internal **Microservices (Inventory, Payment, Notifications)** via **gRPC**.

## Features
- **FastAPI Gateway**: Provides REST endpoints for external clients.
- **gRPC Services**: Internal services for high-performance communication.
- **Streaming**: Notification service uses server-side gRPC streaming.
- **Dependency Management**: Powered by `uv`.
- **Type Safety**: Protocol Buffers define the service contracts.

## Project Structure
- `plans/`: Project plans and architecture details.
- `protos/`: Protocol Buffer definitions.
- `src/gateway/`: FastAPI application acting as a gRPC client.
- `src/inventory/`: gRPC service for inventory management.
- `src/payment/`: gRPC service for payment processing.
- `src/notifications/`: gRPC service for real-time order status (streaming).
- `scripts/`: Generation scripts for gRPC code.

## Getting Started

### 1. Prerequisites
- [uv](https://github.com/astral-sh/uv) installed.

### 2. Setup
```bash
# Install dependencies
uv sync

# Generate gRPC code from protos
uv run scripts/generate_protos.sh
```

### 3. Running the Services
Open separate terminals for each service:

**Inventory Service:**
```bash
uv run python src/inventory/service.py
```

**Payment Service:**
```bash
uv run python src/payment/service.py
```

**Notification Service:**
```bash
uv run python src/notifications/service.py
```

**FastAPI Gateway:**
```bash
uv run python src/gateway/main.py
```

### 4. Testing the API
Once the services are running, you can interact with the Gateway at `http://localhost:8000`.

**Check Stock:**
```bash
curl http://localhost:8000/items/item_1/stock
```

**Place Order:**
```bash
curl -X POST http://localhost:8000/orders \
     -H "Content-Type: application/json" \
     -d '{"item_id": "item_1", "quantity": 2, "amount": 150.0}'
```

## Why gRPC here?
- **Performance**: Binary serialization makes service-to-service calls much faster than JSON/REST.
- **Contract-First**: Protos ensure that the Gateway and Services always agree on the data structure.
- **Streaming**: The Notification service can keep a connection open and push updates to the Gateway as they happen.
