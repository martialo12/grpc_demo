import grpc
from concurrent import futures
import time
import sys
import os

# Add the generated files path to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../gateway/grpc_clients")))

import inventory_pb2
import inventory_pb2_grpc

class InventoryService(inventory_pb2_grpc.InventoryServiceServicer):
    def __init__(self):
        # Mock database
        self.stock = {
            "item_1": 100,
            "item_2": 50,
            "item_3": 0
        }

    def CheckStock(self, request, context):
        print(f"Checking stock for item: {request.item_id}")
        quantity = self.stock.get(request.item_id, 0)
        return inventory_pb2.StockResponse(
            item_id=request.item_id,
            available_quantity=quantity
        )

    def ReserveItems(self, request, context):
        print(f"Reserving {request.quantity} of item: {request.item_id}")
        current_stock = self.stock.get(request.item_id, 0)
        
        if current_stock >= request.quantity:
            self.stock[request.item_id] -= request.quantity
            return inventory_pb2.ReserveResponse(
                success=True,
                message=f"Successfully reserved {request.quantity} units."
            )
        else:
            return inventory_pb2.ReserveResponse(
                success=False,
                message="Insufficient stock."
            )

def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    inventory_pb2_grpc.add_InventoryServiceServicer_to_server(InventoryService(), server)
    server.add_insecure_port('[::]:50051')
    print("Inventory Service starting on port 50051...")
    server.start()
    server.wait_for_termination()

if __name__ == "__main__":
    serve()
