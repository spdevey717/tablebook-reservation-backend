from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse

ALLOWED_IP = "100.20.5.228"

class IPAllowMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        client_ip = request.client.host

        if client_ip != ALLOWED_IP:
            return JSONResponse(
                status_code=403,
                content={"detail": f"Access denied for IP: {client_ip}"},
            )

        return await call_next(request)