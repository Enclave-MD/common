from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST
from fastapi import Request, Response
import time

# Create custom metrics
http_requests_total = Counter(
    'http_requests_total',
    'Total number of HTTP requests',
    ['method', 'endpoint', 'status_code']
)

http_request_duration_seconds = Histogram(
    'http_request_duration_seconds',
    'Duration of HTTP requests in seconds',
    ['method', 'endpoint', 'status_code'],
    buckets=[0.1, 0.3, 0.5, 0.7, 1, 3, 5, 7, 10]
)

document_operations_total = Counter(
    'document_operations_total',
    'Total number of document operations',
    ['operation', 'status']
)

file_upload_size_bytes = Histogram(
    'file_upload_size_bytes',
    'Size of uploaded files in bytes',
    ['file_type'],
    buckets=[1024, 10240, 102400, 1048576, 10485760, 104857600, 1073741824]
)

active_connections = Gauge(
    'active_connections',
    'Number of active connections'
)

database_connections = Gauge(
    'database_connections_active',
    'Number of active database connections'
)

minio_operations_total = Counter(
    'minio_operations_total',
    'Total number of MinIO operations',
    ['operation', 'status']
)

rabbitmq_messages_total = Counter(
    'rabbitmq_messages_total',
    'Total number of RabbitMQ messages',
    ['queue', 'status']
)

# Middleware to collect metrics
async def metrics_middleware(request: Request, call_next):
    start_time = time.time()
    
    # Increment active connections
    active_connections.inc()
    
    try:
        response = await call_next(request)
        
        # Calculate duration
        duration = time.time() - start_time
        
        # Extract endpoint from path
        endpoint = request.url.path
        if endpoint.startswith('/documents'):
            endpoint = '/documents'
        elif endpoint.startswith('/health'):
            endpoint = '/health'
        else:
            endpoint = 'other'
        
        # Record metrics
        http_requests_total.labels(
            method=request.method,
            endpoint=endpoint,
            status_code=response.status_code
        ).inc()
        
        http_request_duration_seconds.labels(
            method=request.method,
            endpoint=endpoint,
            status_code=response.status_code
        ).observe(duration)
        
        return response
        
    finally:
        # Decrement active connections
        active_connections.dec()

# Helper functions
def record_document_operation(operation: str, status: str):
    """Record a document operation"""
    document_operations_total.labels(operation=operation, status=status).inc()

def record_file_upload(file_size: int, file_type: str = 'unknown'):
    """Record file upload metrics"""
    file_upload_size_bytes.labels(file_type=file_type).observe(file_size)

def record_minio_operation(operation: str, status: str):
    """Record MinIO operation"""
    minio_operations_total.labels(operation=operation, status=status).inc()

def record_rabbitmq_message(queue: str, status: str):
    """Record RabbitMQ message"""
    rabbitmq_messages_total.labels(queue=queue, status=status).inc()

def set_database_connections(count: int):
    """Set database connection count"""
    database_connections.set(count)

def get_metrics():
    """Get all metrics in Prometheus format"""
    return generate_latest()

def get_metrics_content_type():
    """Get the content type for metrics"""
    return CONTENT_TYPE_LATEST