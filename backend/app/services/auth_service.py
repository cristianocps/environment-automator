"""
Authentication service for OAuth and user management.
"""
from datetime import datetime
from typing import Optional, Dict, Any
from sqlalchemy.orm import Session
import httpx

from app.models.user import User
from app.schemas.auth import UserCreate, TokenResponse
from app.utils.security import create_access_token, create_refresh_token
from app.config import settings


class AuthService:
    """Service for handling authentication operations."""

    @staticmethod
    async def get_github_oauth_url(state: Optional[str] = None) -> str:
        """
        Get GitHub OAuth authorization URL.

        Args:
            state: Optional state parameter for CSRF protection

        Returns:
            Authorization URL
        """
        params = {
            "client_id": settings.GITHUB_CLIENT_ID,
            "redirect_uri": settings.GITHUB_REDIRECT_URI,
            "scope": "user:email",
        }
        if state:
            params["state"] = state

        query_string = "&".join([f"{k}={v}" for k, v in params.items()])
        return f"{settings.GITHUB_AUTHORIZE_URL}?{query_string}"

    @staticmethod
    async def get_google_oauth_url(state: Optional[str] = None) -> str:
        """
        Get Google OAuth authorization URL.

        Args:
            state: Optional state parameter for CSRF protection

        Returns:
            Authorization URL
        """
        params = {
            "client_id": settings.GOOGLE_CLIENT_ID,
            "redirect_uri": settings.GOOGLE_REDIRECT_URI,
            "response_type": "code",
            "scope": "openid email profile",
        }
        if state:
            params["state"] = state

        query_string = "&".join([f"{k}={v}" for k, v in params.items()])
        return f"{settings.GOOGLE_AUTHORIZE_URL}?{query_string}"

    @staticmethod
    async def exchange_github_code(code: str) -> Dict[str, Any]:
        """
        Exchange GitHub authorization code for access token.

        Args:
            code: Authorization code from GitHub

        Returns:
            Access token response

        Raises:
            Exception: If token exchange fails
        """
        async with httpx.AsyncClient() as client:
            response = await client.post(
                settings.GITHUB_TOKEN_URL,
                data={
                    "client_id": settings.GITHUB_CLIENT_ID,
                    "client_secret": settings.GITHUB_CLIENT_SECRET,
                    "code": code,
                    "redirect_uri": settings.GITHUB_REDIRECT_URI,
                },
                headers={"Accept": "application/json"},
            )
            response.raise_for_status()
            return response.json()

    @staticmethod
    async def exchange_google_code(code: str) -> Dict[str, Any]:
        """
        Exchange Google authorization code for access token.

        Args:
            code: Authorization code from Google

        Returns:
            Access token response

        Raises:
            Exception: If token exchange fails
        """
        async with httpx.AsyncClient() as client:
            response = await client.post(
                settings.GOOGLE_TOKEN_URL,
                data={
                    "client_id": settings.GOOGLE_CLIENT_ID,
                    "client_secret": settings.GOOGLE_CLIENT_SECRET,
                    "code": code,
                    "redirect_uri": settings.GOOGLE_REDIRECT_URI,
                    "grant_type": "authorization_code",
                },
                headers={"Accept": "application/json"},
            )
            response.raise_for_status()
            return response.json()

    @staticmethod
    async def get_github_user(access_token: str) -> Dict[str, Any]:
        """
        Get GitHub user information.

        Args:
            access_token: GitHub access token

        Returns:
            User information

        Raises:
            Exception: If request fails
        """
        async with httpx.AsyncClient() as client:
            response = await client.get(
                settings.GITHUB_USER_URL,
                headers={
                    "Authorization": f"Bearer {access_token}",
                    "Accept": "application/json",
                },
            )
            response.raise_for_status()
            return response.json()

    @staticmethod
    async def get_google_user(access_token: str) -> Dict[str, Any]:
        """
        Get Google user information.

        Args:
            access_token: Google access token

        Returns:
            User information

        Raises:
            Exception: If request fails
        """
        async with httpx.AsyncClient() as client:
            response = await client.get(
                settings.GOOGLE_USER_URL,
                headers={
                    "Authorization": f"Bearer {access_token}",
                    "Accept": "application/json",
                },
            )
            response.raise_for_status()
            return response.json()

    @staticmethod
    def get_or_create_user(db: Session, user_data: UserCreate) -> User:
        """
        Get existing user or create new one.

        Args:
            db: Database session
            user_data: User data from OAuth provider

        Returns:
            User instance
        """
        # Try to find existing user
        user = db.query(User).filter(
            User.oauth_provider == user_data.oauth_provider,
            User.oauth_id == user_data.oauth_id
        ).first()

        if user:
            # Update existing user
            user.email = user_data.email
            user.username = user_data.username
            user.avatar_url = user_data.avatar_url
            user.last_login = datetime.utcnow()
            db.commit()
            db.refresh(user)
            return user

        # Create new user
        user = User(
            email=user_data.email,
            username=user_data.username,
            avatar_url=user_data.avatar_url,
            oauth_provider=user_data.oauth_provider,
            oauth_id=user_data.oauth_id,
            last_login=datetime.utcnow(),
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def create_tokens_for_user(user: User) -> TokenResponse:
        """
        Create access and refresh tokens for a user.

        Args:
            user: User instance

        Returns:
            Token response with access and refresh tokens
        """
        access_token = create_access_token(data={"sub": str(user.id)})
        refresh_token = create_refresh_token(data={"sub": str(user.id)})

        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer"
        )
