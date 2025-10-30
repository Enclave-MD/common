import logging
import json
import sys
from datetime import datetime
from typing import Dict, Any, Optional
import traceback

class StructuredLogger:
    def __init__(self, service_name: str = "document-service"):
        self.service_name = service_name
        self.logger = logging.getLogger(service_name)
        self.logger.setLevel(logging.INFO)
        
        # Remove default handlers
        for handler in self.logger.handlers[:]:
            self.logger.removeHandler(handler)
        
        # Create console handler with JSON formatting
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        
        # Create formatter
        formatter = logging.Formatter('%(message)s')
        console_handler.setFormatter(formatter)
        
        self.logger.addHandler(console_handler)
    
    def _format_message(self, level: str, message: str, **kwargs) -> str:
        """Format log message as JSON"""
        log_entry = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "level": level,
            "service": self.service_name,
            "message": message,
            **kwargs
        }
        return json.dumps(log_entry)
    
    def info(self, message: str, **kwargs):
        """Log info message"""
        self.logger.info(self._format_message("INFO", message, **kwargs))
    
    def warning(self, message: str, **kwargs):
        """Log warning message"""
        self.logger.warning(self._format_message("WARNING", message, **kwargs))
    
    def error(self, message: str, **kwargs):
        """Log error message"""
        self.logger.error(self._format_message("ERROR", message, **kwargs))
    
    def debug(self, message: str, **kwargs):
        """Log debug message"""
        self.logger.debug(self._format_message("DEBUG", message, **kwargs))
    
    def log_request(self, method: str, url: str, status_code: int, duration_ms: float, user_id: Optional[int] = None, **kwargs):
        """Log HTTP request"""
        self.info("HTTP request", 
                 method=method, 
                 url=url, 
                 status_code=status_code, 
                 duration_ms=duration_ms,
                 user_id=user_id,
                 **kwargs)
    
    def log_security_event(self, event: str, user_id: Optional[int] = None, **kwargs):
        """Log security-related events"""
        self.warning("Security event", 
                    event=event, 
                    user_id=user_id, 
                    level="security",
                    **kwargs)
    
    def log_document_event(self, event: str, document_id: Optional[int] = None, user_id: Optional[int] = None, **kwargs):
        """Log document-related events"""
        self.info("Document event", 
                 event=event, 
                 document_id=document_id, 
                 user_id=user_id,
                 **kwargs)
    
    def log_error(self, error: Exception, context: Optional[Dict[str, Any]] = None):
        """Log error with context"""
        context = context or {}
        # Remove 'message' key from context to avoid conflict
        context.pop('message', None)
        self.error("Error occurred",
                  error_type=type(error).__name__,
                  error_message=str(error),
                  stack_trace=traceback.format_exc(),
                  **context)

# Create global logger instance
logger = StructuredLogger()

# Request logging middleware
async def log_requests(request, call_next):
    """FastAPI middleware for request logging"""
    start_time = datetime.utcnow()
    
    # Log request
    logger.info("Request received",
               method=request.method,
               url=str(request.url),
               user_agent=request.headers.get("user-agent"),
               client_ip=request.client.host if request.client else None)
    
    # Process request
    response = await call_next(request)
    
    # Calculate duration
    duration = (datetime.utcnow() - start_time).total_seconds() * 1000
    
    # Log response
    logger.log_request(
        method=request.method,
        url=str(request.url),
        status_code=response.status_code,
        duration_ms=duration
    )
    
    return response