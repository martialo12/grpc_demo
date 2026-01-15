from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import grpc
import sys
import os

# Add the generated files path to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "grpc_clients")))

import inventory_pb2
import inventory_pb2_grpc
import payment_pb2
import payment_pb2_grpc

app = FastAPI(title="Order Gateway API")

# gRPC channel setup
inventory_channel = grpc.insecure_channel('localhost:50051')
inventory_stub = inventory_pb2_grpc.InventoryServiceStub(inventory_channel)

payment_channel = grpc.insecure_channel('localhost:50052')
payment_stub = payment_pb2_grpc.PaymentServiceStub(payment_channel)

class OrderRequest(BaseModel):
    item_id: str
    quantity: int
    amount: float
    currency: str = "USD"

@app.get("/items/{item_id}/stock")
async def get_stock(item_id: str):
    try:
        response = inventory_stub.CheckStock(inventory_pb2.StockRequest(item_id=item_id))
        return {"item_id": response.item_id, "available_quantity": response.available_quantity}
    except grpc.RpcError as e:
        raise HTTPException(status_code=503, detail=f"Inventory service unavailable: {e.code()}")

@app.post("/orders")
async def place_order(order: OrderRequest):
    # 1. Check Stock
    try:
        stock_response = inventory_stub.CheckStock(inventory_pb2.StockRequest(item_id=order.item_id))
        if stock_response.available_quantity < order.quantity:
            raise HTTPException(status_code=400, detail="Insufficient stock")
        
        # 2. Reserve Items
        reserve_response = inventory_stub.ReserveItems(
            inventory_pb2.ReserveRequest(item_id=order.item_id, quantity=order.quantity)
        )
        if not reserve_response.success:
            raise HTTPException(status_code=400, detail=reserve_response.message)
        
        # 3. Process Payment
        payment_response = payment_stub.ProcessPayment(
            payment_pb2.PaymentRequest(order_id="order_123", amount=order.amount, currency=order.currency)
        )
        
        if not payment_response.success:
            # In a real app, you would compensate (un-reserve stock) here
            raise HTTPException(status_code=400, detail=payment_response.error_message)
            
        return {
            "status": "success",
            "transaction_id": payment_response.transaction_id,
            "message": "Order placed successfully"
        }
        
    except grpc.RpcError as e:
        raise HTTPException(status_code=503, detail=f"Service error: {e.code()}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
