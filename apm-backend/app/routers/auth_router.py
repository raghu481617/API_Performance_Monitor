import logging
from fastapi import APIRouter, Form
from app.logic.auth_logic import register_user, login_user, refresh_access_token, logout_user
from app.models.user_model import UserCreate

logger = logging.getLogger(__name__)


class AuthRouter:
    def __init__(self):
        self.router = APIRouter(prefix="/api/v1/auth", tags=["Auth"])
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

    async def register(
        self,
        name: str = Form(...),
        email: str = Form(...),
        password: str = Form(...),
    ):
        logger.info(f"[auth_router] POST /register — email={email}")
        user_data = UserCreate(name=name, email=email, password=password)
        user = await register_user(user_data)
        return {"user_id": user.id, "email": user.email}

    async def login(
        self,
        email: str = Form(...),
        password: str = Form(...),
    ):
        logger.info(f"[auth_router] POST /login — email={email}")
        token_response = await login_user(email=email, password=password)
        return token_response

    async def refresh_token(
        self,
        refresh_token: str = Form(...),
    ):
        logger.info("[auth_router] POST /refresh")
        return await refresh_access_token(refresh_token)

    async def logout(
        self,
        refresh_token: str = Form(...),
    ):
        logger.info("[auth_router] POST /logout")
        return await logout_user(refresh_token)


# Instantiate and export
auth_router = AuthRouter().router
