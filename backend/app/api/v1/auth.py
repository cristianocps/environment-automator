"""
Authentication API endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.schemas.auth import TokenResponse, TokenRefreshRequest, UserResponse, UserCreate
from app.services.auth_service import AuthService
from app.utils.security import verify_token, create_access_token, create_refresh_token
from app.config import settings

router = APIRouter(prefix="/auth", tags=["authentication"])


@router.get("/github/login")
async def github_login():
    """
    Initiate GitHub OAuth login.
    Redirects user to GitHub authorization page.
    """
    auth_url = await AuthService.get_github_oauth_url()
    return RedirectResponse(url=auth_url)


@router.get("/github/callback")
async def github_callback(code: str, db: Session = Depends(get_db)):
    """
    GitHub OAuth callback endpoint.
    Exchanges code for tokens and creates/updates user.
    """
    try:
        # Exchange code for access token
        token_response = await AuthService.exchange_github_code(code)
        access_token = token_response.get("access_token")

        if not access_token:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to get access token from GitHub"
            )

        # Get user info from GitHub
        github_user = await AuthService.get_github_user(access_token)

        # Create or update user
        user_data = UserCreate(
            email=github_user.get("email") or f"{github_user['login']}@github.local",
            username=github_user.get("login"),
            avatar_url=github_user.get("avatar_url"),
            oauth_provider="github",
            oauth_id=str(github_user["id"])
        )

        user = AuthService.get_or_create_user(db, user_data)

        # Create JWT tokens
        tokens = AuthService.create_tokens_for_user(user)

        # Redirect to frontend with tokens in URL fragments
        redirect_url = f"{settings.FRONTEND_URL}/auth/callback?access_token={tokens.access_token}&refresh_token={tokens.refresh_token}"
        return RedirectResponse(url=redirect_url)

    except Exception as e:
        # Redirect to frontend with error
        redirect_url = f"{settings.FRONTEND_URL}/auth/callback?error={str(e)}"
        return RedirectResponse(url=redirect_url)


@router.get("/google/login")
async def google_login():
    """
    Initiate Google OAuth login.
    Redirects user to Google authorization page.
    """
    auth_url = await AuthService.get_google_oauth_url()
    return RedirectResponse(url=auth_url)


@router.get("/google/callback")
async def google_callback(code: str, db: Session = Depends(get_db)):
    """
    Google OAuth callback endpoint.
    Exchanges code for tokens and creates/updates user.
    """
    try:
        # Exchange code for access token
        token_response = await AuthService.exchange_google_code(code)
        access_token = token_response.get("access_token")

        if not access_token:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to get access token from Google"
            )

        # Get user info from Google
        google_user = await AuthService.get_google_user(access_token)

        # Create or update user
        user_data = UserCreate(
            email=google_user.get("email"),
            username=google_user.get("name"),
            avatar_url=google_user.get("picture"),
            oauth_provider="google",
            oauth_id=google_user["id"]
        )

        user = AuthService.get_or_create_user(db, user_data)

        # Create JWT tokens
        tokens = AuthService.create_tokens_for_user(user)

        # Redirect to frontend with tokens in URL fragments
        redirect_url = f"{settings.FRONTEND_URL}/auth/callback?access_token={tokens.access_token}&refresh_token={tokens.refresh_token}"
        return RedirectResponse(url=redirect_url)

    except Exception as e:
        # Redirect to frontend with error
        redirect_url = f"{settings.FRONTEND_URL}/auth/callback?error={str(e)}"
        return RedirectResponse(url=redirect_url)


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(
    request: TokenRefreshRequest,
    db: Session = Depends(get_db)
):
    """
    Refresh access token using refresh token.
    """
    payload = verify_token(request.refresh_token)

    if payload is None or payload.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )

    user_id = payload.get("sub")
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )

    # Verify user exists and is active
    from app.models.user import User
    user = db.query(User).filter(User.id == user_id).first()
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive"
        )

    # Create new tokens
    access_token = create_access_token(data={"sub": str(user.id)})
    new_refresh_token = create_refresh_token(data={"sub": str(user.id)})

    return TokenResponse(
        access_token=access_token,
        refresh_token=new_refresh_token,
        token_type="bearer"
    )


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user = Depends(get_current_user)):
    """
    Get current authenticated user information.
    """
    return current_user


@router.post("/logout")
async def logout(current_user = Depends(get_current_user)):
    """
    Logout current user.
    Note: With JWT, logout is handled client-side by removing tokens.
    This endpoint is here for consistency and potential future server-side logout logic.
    """
    return {"success": True, "message": "Logged out successfully"}
