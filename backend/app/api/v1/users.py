"""
User management API endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.models.configuration import Configuration
from app.models.software import Software
from app.models.installation import InstallationSession
from app.schemas.user import UserProfileResponse, UserStatsResponse
from app.schemas.auth import UserUpdate, UserResponse

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=UserProfileResponse)
async def get_my_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get current user profile with statistics.
    """
    # Calculate statistics
    total_configurations = db.query(func.count(Configuration.id)).filter(
        Configuration.user_id == current_user.id
    ).scalar()

    total_installations = db.query(func.count(InstallationSession.id)).join(
        Configuration
    ).filter(Configuration.user_id == current_user.id).scalar()

    total_custom_software = db.query(func.count(Software.id)).filter(
        Software.created_by == current_user.id,
        Software.is_curated == False
    ).scalar()

    last_installation = db.query(InstallationSession.created_at).join(
        Configuration
    ).filter(Configuration.user_id == current_user.id).order_by(
        InstallationSession.created_at.desc()
    ).first()

    stats = UserStatsResponse(
        total_configurations=total_configurations or 0,
        total_installations=total_installations or 0,
        total_custom_software=total_custom_software or 0,
        last_installation=last_installation[0] if last_installation else None
    )

    return UserProfileResponse(
        id=current_user.id,
        email=current_user.email,
        username=current_user.username,
        avatar_url=current_user.avatar_url,
        oauth_provider=current_user.oauth_provider,
        created_at=current_user.created_at,
        last_login=current_user.last_login,
        stats=stats
    )


@router.put("/me", response_model=UserResponse)
async def update_my_profile(
    user_update: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Update current user profile.
    """
    if user_update.username is not None:
        current_user.username = user_update.username
    if user_update.avatar_url is not None:
        current_user.avatar_url = user_update.avatar_url

    db.commit()
    db.refresh(current_user)

    return current_user


@router.delete("/me")
async def delete_my_account(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Delete current user account.
    This will cascade delete all related data (configurations, installations, etc.)
    """
    db.delete(current_user)
    db.commit()

    return {"success": True, "message": "Account deleted successfully"}


@router.get("/me/stats", response_model=UserStatsResponse)
async def get_my_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get current user statistics.
    """
    total_configurations = db.query(func.count(Configuration.id)).filter(
        Configuration.user_id == current_user.id
    ).scalar()

    total_installations = db.query(func.count(InstallationSession.id)).join(
        Configuration
    ).filter(Configuration.user_id == current_user.id).scalar()

    total_custom_software = db.query(func.count(Software.id)).filter(
        Software.created_by == current_user.id,
        Software.is_curated == False
    ).scalar()

    last_installation = db.query(InstallationSession.created_at).join(
        Configuration
    ).filter(Configuration.user_id == current_user.id).order_by(
        InstallationSession.created_at.desc()
    ).first()

    return UserStatsResponse(
        total_configurations=total_configurations or 0,
        total_installations=total_installations or 0,
        total_custom_software=total_custom_software or 0,
        last_installation=last_installation[0] if last_installation else None
    )
