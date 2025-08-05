import time
import json
import logging
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response
from typing import Dict, Any, Optional, Tuple
import uuid

logger = logging.getLogger(__name__)

class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """
    Middleware for logging HTTP requests and responses.
    """
    
    async def dispatch(
        self, 
        request: Request, 
        call_next: RequestResponseEndpoint
    ) -> Response:
        # Generate a unique request ID
        request_id = str(uuid.uuid4())
        request.state.request_id = request_id
        
        # Skip logging for health checks and other noise
        if request.url.path in ["/health", "/favicon.ico"]:
            return await call_next(request)
        
        # Log request
        start_time = time.time()
        
        # Get request details
        request_info = await self._get_request_info(request)
        
        # Log request
        logger.info(
            "Request received",
            extra={
                "request_id": request_id,
                "type": "request",
                **request_info
            }
        )
        
        # Process request
        try:
            response = await call_next(request)
            process_time = time.time() - start_time
            response.headers["X-Process-Time"] = str(process_time)
            response.headers["X-Request-ID"] = request_id
            
            # Log response
            response_info = self._get_response_info(response, process_time)
            
            # Log at appropriate level based on status code
            if 500 <= response.status_code < 600:
                log_level = logging.ERROR
            elif 400 <= response.status_code < 500:
                log_level = logging.WARNING
            else:
                log_level = logging.INFO
                
            logger.log(
                log_level,
                "Request processed",
                extra={
                    "request_id": request_id,
                    "type": "response",
                    **request_info,
                    **response_info
                }
            )
            
            return response
            
        except Exception as e:
            # Log the exception
            process_time = time.time() - start_time
            logger.exception(
                "Request failed",
                extra={
                    "request_id": request_id,
                    "type": "error",
                    "error": str(e),
                    "error_type": e.__class__.__name__,
                    "process_time": process_time,
                    **request_info
                }
            )
            raise
    
    async def _get_request_info(self, request: Request) -> Dict[str, Any]:
        """Extract request information for logging."""
        # Get client IP
        if "x-forwarded-for" in request.headers:
            ip = request.headers["x-forwarded-for"].split(",")[0]
        else:
            ip = request.client.host if request.client else "unknown"
        
        # Get request body if it's JSON
        body = {}
        content_type = request.headers.get("content-type", "")
        
        if "application/json" in content_type:
            try:
                body_bytes = await request.body()
                if body_bytes:
                    body = json.loads(body_bytes)
                    # Don't log sensitive fields
                    if isinstance(body, dict):
                        body = self._sanitize_body(body)
            except Exception:
                # If we can't parse the body, just log the raw bytes
                body = {"_parse_error": "Could not parse request body as JSON"}
        
        # Get query params
        query_params = dict(request.query_params)
        
        # Get headers (sanitized)
        headers = dict(request.headers)
        self._sanitize_headers(headers)
        
        return {
            "method": request.method,
            "url": str(request.url),
            "path": request.url.path,
            "query_params": query_params,
            "headers": headers,
            "client_ip": ip,
            "body": body,
        }
    
    def _get_response_info(
        self, 
        response: Response, 
        process_time: float
    ) -> Dict[str, Any]:
        """Extract response information for logging."""
        info = {
            "status_code": response.status_code,
            "process_time": process_time,
        }
        
        # Try to get response body for error responses
        if hasattr(response, "body") and 400 <= response.status_code < 600:
            try:
                # This might not work for all response types
                body = response.body
                if isinstance(body, bytes):
                    body = body.decode()
                info["response_body"] = body
            except Exception:
                pass
                
        return info
    
    def _sanitize_body(self, body: Dict[str, Any]) -> Dict[str, Any]:
        """Remove sensitive information from request body."""
        sensitive_fields = [
            "password", 
            "new_password", 
            "current_password",
            "token",
            "access_token",
            "refresh_token",
            "authorization",
            "api_key",
            "credit_card",
            "cvv",
            "ssn",
            "social_security"
        ]
        
        def sanitize(value: Any) -> Any:
            if isinstance(value, dict):
                return {k: sanitize(v) for k, v in value.items()}
            elif isinstance(value, list):
                return [sanitize(item) for item in value]
            elif isinstance(value, str) and any(field in value.lower() for field in sensitive_fields):
                return "[REDACTED]"
            return value
        
        return sanitize(body)
    
    def _sanitize_headers(self, headers: Dict[str, str]) -> None:
        """Remove sensitive information from headers."""
        sensitive_headers = [
            "authorization",
            "cookie",
            "set-cookie",
            "x-api-key",
            "x-secret-key",
            "proxy-authorization"
        ]
        
        for header in sensitive_headers:
            if header in headers:
                headers[header] = "[REDACTED]"
            
            # Case-insensitive check
            for h in list(headers.keys()):
                if h.lower() == header and h != header:
                    headers[h] = "[REDACTED]"
