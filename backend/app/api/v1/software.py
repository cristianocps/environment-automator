"""
Software catalog API endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_, func
from typing import Optional, List
from math import ceil

from app.database import get_db
from app.dependencies import get_current_user, get_optional_current_user
from app.models.user import User
from app.models.software import Software, InstallationMethod, SoftwareTag
from app.schemas.software import (
    SoftwareResponse,
    SoftwareDetailResponse,
    SoftwareCreate,
    SoftwareUpdate,
    SoftwareListResponse,
    InstallationMethodResponse,
    InstallationMethodCreate,
    InstallationMethodUpdate,
    SoftwareTagResponse
)
from app.cache import Cache

router = APIRouter(prefix="/software", tags=["software"])


@router.get("", response_model=SoftwareListResponse)
async def list_curated_software(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    category: Optional[str] = None,
    platform: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user)
):
    """
    List curated software catalog with pagination and filtering.
    Cached for 5 minutes to improve performance.
    """
    # Generate cache key
    cache_key = Cache._generate_key(
        "software:list",
        page=page,
        per_page=per_page,
        category=category,
        platform=platform
    )

    # Try to get from cache
    cached_result = Cache.get(cache_key)
    if cached_result is not None:
        return cached_result

    # Query database
    query = db.query(Software).filter(
        Software.is_curated == True,
        Software.is_active == True
    )

    # Filter by category
    if category:
        query = query.filter(Software.category == category)

    # Filter by platform (if specified, only show software with methods for that platform)
    if platform:
        query = query.join(InstallationMethod).filter(
            or_(
                InstallationMethod.platform == platform,
                InstallationMethod.platform == 'all'
            )
        ).distinct()

    # Get total count
    total = query.count()

    # Apply pagination
    offset = (page - 1) * per_page
    items = query.offset(offset).limit(per_page).all()

    result = SoftwareListResponse(
        items=items,
        total=total,
        page=page,
        per_page=per_page,
        total_pages=ceil(total / per_page) if total > 0 else 0
    )

    # Cache the result for 5 minutes
    Cache.set(cache_key, result, ttl=300)

    return result


@router.get("/search", response_model=SoftwareListResponse)
async def search_software(
    q: str = Query(..., min_length=1),
    category: Optional[str] = None,
    platform: Optional[str] = None,
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """
    Search software by name or description.
    Cached for 5 minutes to improve performance.
    """
    # Generate cache key
    cache_key = Cache._generate_key(
        "software:search",
        q=q,
        category=category,
        platform=platform,
        page=page,
        per_page=per_page
    )

    # Try to get from cache
    cached_result = Cache.get(cache_key)
    if cached_result is not None:
        return cached_result

    # Query database
    query = db.query(Software).filter(
        Software.is_curated == True,
        Software.is_active == True,
        or_(
            Software.name.ilike(f"%{q}%"),
            Software.description.ilike(f"%{q}%")
        )
    )

    if category:
        query = query.filter(Software.category == category)

    if platform:
        query = query.join(InstallationMethod).filter(
            or_(
                InstallationMethod.platform == platform,
                InstallationMethod.platform == 'all'
            )
        ).distinct()

    total = query.count()
    offset = (page - 1) * per_page
    items = query.offset(offset).limit(per_page).all()

    result = SoftwareListResponse(
        items=items,
        total=total,
        page=page,
        per_page=per_page,
        total_pages=ceil(total / per_page) if total > 0 else 0
    )

    # Cache the result for 5 minutes
    Cache.set(cache_key, result, ttl=300)

    return result


@router.get("/categories", response_model=List[str])
async def list_categories(db: Session = Depends(get_db)):
    """
    List all unique software categories.
    Cached for 30 minutes as categories rarely change.
    """
    cache_key = "software:categories"

    # Try to get from cache
    cached_result = Cache.get(cache_key)
    if cached_result is not None:
        return cached_result

    # Query database
    categories = db.query(Software.category).filter(
        Software.is_curated == True,
        Software.is_active == True,
        Software.category.isnot(None)
    ).distinct().all()

    result = [cat[0] for cat in categories if cat[0]]

    # Cache for 30 minutes (categories rarely change)
    Cache.set(cache_key, result, ttl=1800)

    return result


@router.get("/tags", response_model=List[SoftwareTagResponse])
async def list_tags(db: Session = Depends(get_db)):
    """
    List all software tags.
    Cached for 30 minutes as tags rarely change.
    """
    cache_key = "software:tags"

    # Try to get from cache
    cached_result = Cache.get(cache_key)
    if cached_result is not None:
        return cached_result

    # Query database
    tags = db.query(SoftwareTag).all()

    # Cache for 30 minutes
    Cache.set(cache_key, tags, ttl=1800)

    return tags


@router.get("/{software_id}", response_model=SoftwareDetailResponse)
async def get_software(
    software_id: str,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user)
):
    """
    Get software details by ID.
    Cached for 10 minutes for curated software.
    """
    # Only cache curated software (custom software needs real-time access)
    cache_key = f"software:detail:{software_id}"
    cached_result = Cache.get(cache_key)

    if cached_result is not None:
        # Verify access for custom software from cache
        if not cached_result.is_curated:
            if not current_user or cached_result.created_by != current_user.id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Access denied"
                )
        return cached_result

    # Query database
    software = db.query(Software).filter(Software.id == software_id).first()

    if not software:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Software not found"
        )

    # If software is custom (not curated), verify user owns it
    if not software.is_curated:
        if not current_user or software.created_by != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
    else:
        # Only cache curated software for 10 minutes
        Cache.set(cache_key, software, ttl=600)

    return software


@router.get("/{software_id}/methods", response_model=List[InstallationMethodResponse])
async def get_installation_methods(
    software_id: str,
    platform: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    Get installation methods for a software.
    Optionally filter by platform.
    Cached for 10 minutes.
    """
    # Generate cache key
    cache_key = Cache._generate_key(
        "software:methods",
        software_id=software_id,
        platform=platform
    )

    # Try to get from cache
    cached_result = Cache.get(cache_key)
    if cached_result is not None:
        return cached_result

    # Query database
    query = db.query(InstallationMethod).filter(
        InstallationMethod.software_id == software_id
    )

    if platform:
        query = query.filter(
            or_(
                InstallationMethod.platform == platform,
                InstallationMethod.platform == 'all'
            )
        )

    methods = query.order_by(InstallationMethod.priority.desc()).all()

    # Cache for 10 minutes
    Cache.set(cache_key, methods, ttl=600)

    return methods


# Custom Software Endpoints (User-specific)

@router.get("/custom", response_model=List[SoftwareResponse])
async def list_custom_software(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    List current user's custom software.
    """
    software = db.query(Software).filter(
        Software.created_by == current_user.id,
        Software.is_curated == False,
        Software.is_active == True
    ).all()

    return software


@router.post("/custom", response_model=SoftwareResponse, status_code=status.HTTP_201_CREATED)
async def create_custom_software(
    software_data: SoftwareCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Create a custom software entry.
    Invalidates related caches.
    """
    software = Software(
        name=software_data.name,
        description=software_data.description,
        category=software_data.category,
        official_website=software_data.official_website,
        logo_url=software_data.logo_url,
        is_curated=False,
        created_by=current_user.id
    )

    db.add(software)
    db.commit()
    db.refresh(software)

    # Invalidate software list cache for this user
    # (Custom software doesn't affect curated lists, so we don't need to clear those)

    return software


@router.get("/custom/{software_id}", response_model=SoftwareDetailResponse)
async def get_custom_software(
    software_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get custom software details.
    """
    software = db.query(Software).filter(
        Software.id == software_id,
        Software.created_by == current_user.id,
        Software.is_curated == False
    ).first()

    if not software:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Custom software not found"
        )

    return software


@router.put("/custom/{software_id}", response_model=SoftwareResponse)
async def update_custom_software(
    software_id: str,
    software_update: SoftwareUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Update custom software.
    Invalidates related caches.
    """
    software = db.query(Software).filter(
        Software.id == software_id,
        Software.created_by == current_user.id,
        Software.is_curated == False
    ).first()

    if not software:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Custom software not found"
        )

    # Update fields
    if software_update.name is not None:
        software.name = software_update.name
    if software_update.description is not None:
        software.description = software_update.description
    if software_update.category is not None:
        software.category = software_update.category
    if software_update.official_website is not None:
        software.official_website = software_update.official_website
    if software_update.logo_url is not None:
        software.logo_url = software_update.logo_url

    db.commit()
    db.refresh(software)

    # Invalidate cache for this software
    Cache.delete(f"software:detail:{software_id}")
    Cache.delete_pattern(f"software:methods:{software_id}*")

    return software


@router.delete("/custom/{software_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_custom_software(
    software_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Delete custom software.
    Invalidates related caches.
    """
    software = db.query(Software).filter(
        Software.id == software_id,
        Software.created_by == current_user.id,
        Software.is_curated == False
    ).first()

    if not software:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Custom software not found"
        )

    db.delete(software)
    db.commit()

    # Invalidate all caches related to this software
    Cache.delete(f"software:detail:{software_id}")
    Cache.delete_pattern(f"software:methods:{software_id}*")

    return None


# Installation Method Endpoints

@router.post("/{software_id}/methods", response_model=InstallationMethodResponse, status_code=status.HTTP_201_CREATED)
async def create_installation_method(
    software_id: str,
    method_data: InstallationMethodCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Add installation method to custom software.
    Invalidates method cache.
    """
    # Verify software exists and user owns it
    software = db.query(Software).filter(
        Software.id == software_id,
        Software.created_by == current_user.id,
        Software.is_curated == False
    ).first()

    if not software:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Custom software not found"
        )

    method = InstallationMethod(
        software_id=software_id,
        **method_data.model_dump()
    )

    db.add(method)
    db.commit()
    db.refresh(method)

    # Invalidate method cache for this software
    Cache.delete_pattern(f"software:methods:{software_id}*")

    return method


@router.put("/{software_id}/methods/{method_id}", response_model=InstallationMethodResponse)
async def update_installation_method(
    software_id: str,
    method_id: str,
    method_update: InstallationMethodUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Update installation method for custom software.
    Invalidates method cache.
    """
    # Verify software and method exist and user owns them
    software = db.query(Software).filter(
        Software.id == software_id,
        Software.created_by == current_user.id,
        Software.is_curated == False
    ).first()

    if not software:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Custom software not found"
        )

    method = db.query(InstallationMethod).filter(
        InstallationMethod.id == method_id,
        InstallationMethod.software_id == software_id
    ).first()

    if not method:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Installation method not found"
        )

    # Update fields
    update_data = method_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(method, field, value)

    db.commit()
    db.refresh(method)

    # Invalidate method cache for this software
    Cache.delete_pattern(f"software:methods:{software_id}*")

    return method


@router.delete("/{software_id}/methods/{method_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_installation_method(
    software_id: str,
    method_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Delete installation method from custom software.
    Invalidates method cache.
    """
    # Verify software and method exist and user owns them
    software = db.query(Software).filter(
        Software.id == software_id,
        Software.created_by == current_user.id,
        Software.is_curated == False
    ).first()

    if not software:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Custom software not found"
        )

    method = db.query(InstallationMethod).filter(
        InstallationMethod.id == method_id,
        InstallationMethod.software_id == software_id
    ).first()

    if not method:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Installation method not found"
        )

    db.delete(method)
    db.commit()

    # Invalidate method cache for this software
    Cache.delete_pattern(f"software:methods:{software_id}*")

    return None
