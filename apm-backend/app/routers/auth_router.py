import logging
from fastapi import APIRouter, Response, Request, HTTPException
from app.logic.auth_logic import register_user, login_user, refresh_access_token, logout_user
from app.models.user_model import UserCreate, UserLogin, TokenRefresh

logger = logging.getLogger(__name__)


class AuthRouter:
    def __init__(self):
        self.router = APIRouter(prefix="/auth", tags=["Auth"])
        self.setup_routes()

    def setup_routes(self):
        # Route definitions first
        self.router.add_api_route(
            "/register",
            self.register,
            methods=["POST"],
            summary="Register a new user",
        )
        self.router.add_api_route(
            "/login",
            self.login,
            methods=["POST"],
            summary="Login and get access token",
        )
        self.router.add_api_route(
            "/refresh",
            self.refresh_token,
            methods=["POST"],
            summary="Refresh access and refresh tokens",
        )
        self.router.add_api_route(
            "/logout",
            self.logout,
            methods=["POST"],
            summary="Logout and invalidate refresh token",
        )

    async def register(self, user_data: UserCreate):
        logger.info(f"[auth_router] POST /register — email={user_data.email}")
        user = await register_user(user_data)
        return {"user_id": user.id, "email": user.email}

    async def login(self, login_data: UserLogin, response: Response):
        logger.info(f"[auth_router] POST /login — email={login_data.email}")
        token_response = await login_user(email=login_data.email, password=login_data.password)
        
        # Set refresh token in HTTP-only cookie
        response.set_cookie(
            key="refresh_token",
            value=token_response["refresh_token"],
            httponly=True,
            secure=True, # Set to True in production
            samesite="lax",
            max_age=7 * 24 * 60 * 60 # 7 days
        )
        
        # Remove refresh token from response body for security
        del token_response["refresh_token"]
        return token_response

    async def refresh_token(self, request: Request, response: Response):
        logger.info("[auth_router] POST /refresh")
        refresh_token = request.cookies.get("refresh_token")
        
        if not refresh_token:
            # Fallback to body for compatibility during transition
            try:
                payload = await request.json()
                refresh_token = payload.get("refresh_token")
            except:
                pass
                
        if not refresh_token:
            raise HTTPException(status_code=401, detail="Refresh token missing")
            
        token_response = await refresh_access_token(refresh_token)
        
        # Rotate refresh token in cookie
        response.set_cookie(
            key="refresh_token",
            value=token_response["refresh_token"],
            httponly=True,
            secure=True,
            samesite="lax",
            max_age=7 * 24 * 60 * 60
        )
        
        del token_response["refresh_token"]
        return token_response

    async def logout(self, request: Request, response: Response):
        logger.info("[auth_router] POST /logout")
        refresh_token = request.cookies.get("refresh_token")
        
        if refresh_token:
            await logout_user(refresh_token)
            
        response.delete_cookie("refresh_token")
        return {"message": "Logged out successfully"}


# Instantiate and export
auth_router = AuthRouter().router
