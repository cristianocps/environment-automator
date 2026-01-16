"""
Software collection management API endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, or_
from typing import List
from math import ceil

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.models.collection import SoftwareCollection, CollectionSoftware
from app.models.software import Software
from app.schemas.collection import (
    SoftwareCollectionResponse,
    SoftwareCollectionDetailResponse,
    SoftwareCollectionListResponse,
    SoftwareCollectionCreate,
    SoftwareCollectionUpdate,
    CollectionSoftwareCreate,
    CollectionSoftwareResponse
)
from app.cache import Cache

router = APIRouter(prefix="/collections", tags=["collections"])


@router.get("", response_model=SoftwareCollectionListResponse)
async def list_collections(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    category: str = Query(None),
    featured_only: bool = Query(False),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    List software collections (public + user's own). Cached for 5 minutes.
    """
    # Generate cache key
    cache_key = Cache._generate_key(
        "collection:list",
        user_id=str(current_user.id),
        page=page,
        per_page=per_page,
        category=category,
        featured_only=featured_only
    )

    # Try to get from cache
    cached_result = Cache.get(cache_key)
    if cached_result is not None:
        return cached_result

    # Query for public collections or user's own
    query = db.query(SoftwareCollection).filter(
        or_(
            SoftwareCollection.is_public == True,
            SoftwareCollection.created_by == current_user.id
        )
    )

    if category:
        query = query.filter(SoftwareCollection.category == category)

    if featured_only:
        query = query.filter(SoftwareCollection.is_featured == True)

    # Order by featured first, then by updated date
    query = query.order_by(
        SoftwareCollection.is_featured.desc(),
        SoftwareCollection.updated_at.desc()
    )

    total = query.count()
    offset = (page - 1) * per_page
    items = query.offset(offset).limit(per_page).all()

    result = SoftwareCollectionListResponse(
        items=items,
        total=total,
        page=page,
        per_page=per_page,
        total_pages=ceil(total / per_page) if total > 0 else 0
    )

    # Cache the result for 5 minutes
    Cache.set(cache_key, result, ttl=300)
    return result


@router.post("", response_model=SoftwareCollectionResponse, status_code=status.HTTP_201_CREATED)
async def create_collection(
    collection_data: SoftwareCollectionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Create a new software collection.
    """
    collection = SoftwareCollection(
        name=collection_data.name,
        description=collection_data.description,
        category=collection_data.category,
        is_public=collection_data.is_public,
        is_featured=False,  # Only admins can make collections featured
        created_by=current_user.id
    )

    db.add(collection)
    db.commit()
    db.refresh(collection)

    # Invalidate user's collection list cache
    Cache.delete_pattern(f"collection:list:user_id={current_user.id}:*")

    return collection


@router.get("/{collection_id}", response_model=SoftwareCollectionDetailResponse)
async def get_collection(
    collection_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get collection details including software list. Cached for 5 minutes.
    """
    # Generate cache key
    cache_key = f"collection:detail:{collection_id}"

    # Try to get from cache
    cached_result = Cache.get(cache_key)
    if cached_result is not None:
        return cached_result

    collection = db.query(SoftwareCollection).filter(
        SoftwareCollection.id == collection_id
    ).first()

    if not collection:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Collection not found"
        )

    # Check access: must be public or owned by user
    if not collection.is_public and collection.created_by != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied to this collection"
        )

    # Count software items
    software_count = db.query(func.count(CollectionSoftware.id)).filter(
        CollectionSoftware.collection_id == collection_id
    ).scalar()

    # Create response
    response = SoftwareCollectionDetailResponse(
        **collection.__dict__,
        software_items=[],
        software_count=software_count or 0
    )

    # Populate software list with details
    collection_software = db.query(CollectionSoftware).filter(
        CollectionSoftware.collection_id == collection_id
    ).order_by(CollectionSoftware.display_order).all()

    response.software_items = collection_software

    # Cache the result for 5 minutes
    Cache.set(cache_key, response, ttl=300)
    return response


@router.put("/{collection_id}", response_model=SoftwareCollectionResponse)
async def update_collection(
    collection_id: str,
    collection_update: SoftwareCollectionUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Update collection details. Only owner can update.
    """
    collection = db.query(SoftwareCollection).filter(
        SoftwareCollection.id == collection_id,
        SoftwareCollection.created_by == current_user.id
    ).first()

    if not collection:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Collection not found or access denied"
        )

    # Update fields
    if collection_update.name is not None:
        collection.name = collection_update.name
    if collection_update.description is not None:
        collection.description = collection_update.description
    if collection_update.category is not None:
        collection.category = collection_update.category
    if collection_update.is_public is not None:
        collection.is_public = collection_update.is_public
    # Note: is_featured can only be set by admins (not implemented yet)

    db.commit()
    db.refresh(collection)

    # Invalidate cache
    Cache.delete(f"collection:detail:{collection_id}")
    Cache.delete_pattern(f"collection:list:*")

    return collection


@router.delete("/{collection_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_collection(
    collection_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Delete a collection. Only owner can delete.
    """
    collection = db.query(SoftwareCollection).filter(
        SoftwareCollection.id == collection_id,
        SoftwareCollection.created_by == current_user.id
    ).first()

    if not collection:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Collection not found or access denied"
        )

    db.delete(collection)
    db.commit()

    # Invalidate cache
    Cache.delete(f"collection:detail:{collection_id}")
    Cache.delete_pattern(f"collection:list:*")

    return None


# Software Management in Collections

@router.get("/{collection_id}/software", response_model=List[CollectionSoftwareResponse])
async def list_collection_software(
    collection_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    List software in a collection. Cached for 5 minutes.
    """
    # Generate cache key
    cache_key = f"collection:software:{collection_id}"

    # Try to get from cache
    cached_result = Cache.get(cache_key)
    if cached_result is not None:
        return cached_result

    # Verify collection exists and access
    collection = db.query(SoftwareCollection).filter(
        SoftwareCollection.id == collection_id
    ).first()

    if not collection:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Collection not found"
        )

    # Check access
    if not collection.is_public and collection.created_by != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied to this collection"
        )

    # Get software list
    collection_software = db.query(CollectionSoftware).filter(
        CollectionSoftware.collection_id == collection_id
    ).order_by(CollectionSoftware.display_order).all()

    # Cache the result for 5 minutes
    Cache.set(cache_key, collection_software, ttl=300)
    return collection_software


@router.post("/{collection_id}/software", response_model=CollectionSoftwareResponse, status_code=status.HTTP_201_CREATED)
async def add_software_to_collection(
    collection_id: str,
    software_data: CollectionSoftwareCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Add software to a collection. Only owner can modify.
    """
    # Verify collection ownership
    collection = db.query(SoftwareCollection).filter(
        SoftwareCollection.id == collection_id,
        SoftwareCollection.created_by == current_user.id
    ).first()

    if not collection:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Collection not found or access denied"
        )

    # Verify software exists
    software = db.query(Software).filter(Software.id == software_data.software_id).first()
    if not software:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Software not found"
        )

    # Check if already added
    existing = db.query(CollectionSoftware).filter(
        CollectionSoftware.collection_id == collection_id,
        CollectionSoftware.software_id == software_data.software_id
    ).first()

    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Software already added to collection"
        )

    # Create collection software entry
    collection_software = CollectionSoftware(
        collection_id=collection_id,
        software_id=software_data.software_id,
        display_order=software_data.display_order
    )

    db.add(collection_software)
    db.commit()
    db.refresh(collection_software)

    # Invalidate cache
    Cache.delete(f"collection:detail:{collection_id}")
    Cache.delete(f"collection:software:{collection_id}")

    return collection_software


@router.delete("/{collection_id}/software/{software_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_software_from_collection(
    collection_id: str,
    software_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Remove software from a collection. Only owner can modify.
    """
    # Verify collection ownership
    collection = db.query(SoftwareCollection).filter(
        SoftwareCollection.id == collection_id,
        SoftwareCollection.created_by == current_user.id
    ).first()

    if not collection:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Collection not found or access denied"
        )

    # Find and delete collection software entry
    collection_software = db.query(CollectionSoftware).filter(
        CollectionSoftware.collection_id == collection_id,
        CollectionSoftware.software_id == software_id
    ).first()

    if not collection_software:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Software not found in collection"
        )

    db.delete(collection_software)
    db.commit()

    # Invalidate cache
    Cache.delete(f"collection:detail:{collection_id}")
    Cache.delete(f"collection:software:{collection_id}")

    return None
