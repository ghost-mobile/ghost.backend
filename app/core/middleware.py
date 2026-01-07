"""
Middleware personnalisés pour la sécurité et le logging
"""
import time
import logging
from typing import Callable
from fastapi import Request, Response
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from app.core.exceptions import GhostException

logger = logging.getLogger(__name__)


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Middleware pour ajouter des headers de sécurité"""
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        response = await call_next(request)
        
        # Security headers
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"
        
        # Remove server header for security
        if "server" in response.headers:
            del response.headers["server"]
        
        return response


class LoggingMiddleware(BaseHTTPMiddleware):
    """Middleware pour le logging anonymisé"""
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        start_time = time.time()
        
        # Log request (anonymized)
        logger.info(
            f"Request: {request.method} {request.url.path} "
            f"- User-Agent: {request.headers.get('user-agent', 'Unknown')[:50]}"
        )
        
        try:
            response = await call_next(request)
            
            # Calculate processing time
            process_time = time.time() - start_time
            
            # Log response (anonymized)
            logger.info(
                f"Response: {response.status_code} "
                f"- Time: {process_time:.3f}s "
                f"- Path: {request.url.path}"
            )
            
            # Add performance header
            response.headers["X-Process-Time"] = str(process_time)
            
            return response
            
        except Exception as e:
            process_time = time.time() - start_time
            logger.error(
                f"Error: {str(e)} "
                f"- Time: {process_time:.3f}s "
                f"- Path: {request.url.path}"
            )
            raise


class ExceptionHandlerMiddleware(BaseHTTPMiddleware):
    """Middleware pour gérer les exceptions personnalisées"""
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        try:
            return await call_next(request)
        except GhostException as e:
            return JSONResponse(
                status_code=e.status_code,
                content={
                    "error": True,
                    "message": e.message,
                    "details": e.details
                }
            )
        except Exception as e:
            logger.error(f"Unhandled exception: {str(e)}")
            return JSONResponse(
                status_code=500,
                content={
                    "error": True,
                    "message": "Erreur interne du serveur"
                }
            )


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Middleware simple de limitation de taux (en mémoire)"""
    
    def __init__(self, app, calls: int = 100, period: int = 60):
        super().__init__(app)
        self.calls = calls
        self.period = period
        self.clients = {}
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        # Get client identifier (anonymized)
        client_id = self._get_client_id(request)
        current_time = time.time()
        
        # Clean old entries
        self._cleanup_old_entries(current_time)
        
        # Check rate limit
        if client_id in self.clients:
            client_data = self.clients[client_id]
            if len(client_data) >= self.calls:
                return JSONResponse(
                    status_code=429,
                    content={
                        "error": True,
                        "message": "Limite de taux dépassée"
                    }
                )
        
        # Add current request
        if client_id not in self.clients:
            self.clients[client_id] = []
        self.clients[client_id].append(current_time)
        
        return await call_next(request)
    
    def _get_client_id(self, request: Request) -> str:
        """Get anonymized client identifier"""
        # Use a hash of IP + User-Agent for anonymization
        import hashlib
        client_ip = request.client.host if request.client else "unknown"
        user_agent = request.headers.get("user-agent", "unknown")
        client_string = f"{client_ip}:{user_agent}"
        return hashlib.sha256(client_string.encode()).hexdigest()[:16]
    
    def _cleanup_old_entries(self, current_time: float):
        """Remove old entries outside the time window"""
        cutoff_time = current_time - self.period
        for client_id in list(self.clients.keys()):
            self.clients[client_id] = [
                timestamp for timestamp in self.clients[client_id]
                if timestamp > cutoff_time
            ]
            if not self.clients[client_id]:
                del self.clients[client_id]