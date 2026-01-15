import grpc
from concurrent import futures
import sys
import os
import uuid

# Add the generated files path to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../gateway/grpc_clients")))

import payment_pb2
import payment_pb2_grpc

class PaymentService(payment_pb2_grpc.PaymentServiceServicer):
    def ProcessPayment(self, request, context):
        print(f"Processing payment for order: {request.order_id}, amount: {request.amount} {request.currency}")
        
        # Mock payment logic
        if request.amount > 1000:
            return payment_pb2.PaymentResponse(
                success=False,
                transaction_id="",
                error_message="Payment amount exceeds limit."
            )
        
        transaction_id = str(uuid.uuid4())
        return payment_pb2.PaymentResponse(
            success=True,
            transaction_id=transaction_id,
            error_message=""
        )

def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    payment_pb2_grpc.add_PaymentServiceServicer_to_server(PaymentService(), server)
    server.add_insecure_port('[::]:50052')
    print("Payment Service starting on port 50052...")
    server.start()
    server.wait_for_termination()

if __name__ == "__main__":
    serve()
