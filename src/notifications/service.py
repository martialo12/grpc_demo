import grpc
from concurrent import futures
import time
import sys
import os
from datetime import datetime

# Add the generated files path to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../gateway/grpc_clients")))

import notifications_pb2
import notifications_pb2_grpc

class NotificationService(notifications_pb2_grpc.NotificationServiceServicer):
    def StreamOrderStatus(self, request, context):
        print(f"Starting status stream for order: {request.order_id}")
        
        statuses = ["Order Received", "Payment Confirmed", "Inventory Reserved", "Preparing for Shipment", "Shipped"]
        
        for status in statuses:
            # Check if client is still connected
            if not context.is_active():
                print(f"Client disconnected for order: {request.order_id}")
                return

            yield notifications_pb2.StatusUpdate(
                order_id=request.order_id,
                status=status,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            )
            time.sleep(2) # Simulate processing time

def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    notifications_pb2_grpc.add_NotificationServiceServicer_to_server(NotificationService(), server)
    server.add_insecure_port('[::]:50053')
    print("Notification Service starting on port 50053...")
    server.start()
    server.wait_for_termination()

if __name__ == "__main__":
    serve()
