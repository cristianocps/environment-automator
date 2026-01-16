"""
Configuration management API endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from math import ceil
import secrets

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.models.configuration import Configuration, ConfigurationSoftware
from app.models.software import Software, InstallationMethod
from app.models.collection import SoftwareCollection, CollectionSoftware
from app.schemas.configuration import (
    ConfigurationResponse,
    ConfigurationDetailResponse,
    ConfigurationListResponse,
    ConfigurationCreate,
    ConfigurationUpdate,
    ConfigurationTokenResponse,
    ConfigurationCloneRequest,
    ConfigurationSoftwareCreate,
    ConfigurationSoftwareResponse,
    ConfigurationSoftwareUpdate,
    SoftwareOrderUpdate
)
from app.schemas.collection import ApplyCollectionRequest
from app.utils.security import generate_configuration_token
from app.cache import Cache

router = APIRouter(prefix="/configurations", tags=["configurations"])


@router.get("", response_model=ConfigurationListResponse)
async def list_configurations(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    List user's configurations with pagination. Cached for 5 minutes.
    """
    # Generate cache key
    cache_key = Cache._generate_key("config:list", user_id=str(current_user.id), page=page, per_page=per_page)

    # Try to get from cache
    cached_result = Cache.get(cache_key)
    if cached_result is not None:
        return cached_result

    query = db.query(Configuration).filter(
        Configuration.user_id == current_user.id
    ).order_by(Configuration.updated_at.desc())

    total = query.count()
    offset = (page - 1) * per_page
    items = query.offset(offset).limit(per_page).all()

    result = ConfigurationListResponse(
        items=items,
        total=total,
        page=page,
        per_page=per_page,
        total_pages=ceil(total / per_page) if total > 0 else 0
    )

    # Cache the result for 5 minutes
    Cache.set(cache_key, result, ttl=300)
    return result


@router.post("", response_model=ConfigurationResponse, status_code=status.HTTP_201_CREATED)
async def create_configuration(
    config_data: ConfigurationCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Create a new configuration.
    """
    # Generate access token for install scripts
    access_token = generate_configuration_token()

    configuration = Configuration(
        name=config_data.name,
        description=config_data.description,
        platform=config_data.platform,
        is_public=config_data.is_public,
        user_id=current_user.id,
        access_token=access_token
    )

    db.add(configuration)
    db.commit()
    db.refresh(configuration)

    # Invalidate user's configuration list cache
    Cache.delete_pattern(f"config:list:user_id={current_user.id}:*")

    return configuration


@router.get("/{config_id}", response_model=ConfigurationDetailResponse)
async def get_configuration(
    config_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get configuration details including software list. Cached for 5 minutes.
    """
    # Generate cache key
    cache_key = f"config:detail:{config_id}"

    # Try to get from cache
    cached_result = Cache.get(cache_key)
    if cached_result is not None:
        return cached_result

    configuration = db.query(Configuration).filter(
        Configuration.id == config_id,
        Configuration.user_id == current_user.id
    ).first()

    if not configuration:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Configuration not found"
        )

    # Count software items
    software_count = db.query(func.count(ConfigurationSoftware.id)).filter(
        ConfigurationSoftware.configuration_id == config_id
    ).scalar()

    # Create response
    response = ConfigurationDetailResponse(
        **configuration.__dict__,
        software=[],  # Will be populated by relationship
        software_count=software_count or 0
    )

    # Populate software list with details
    config_software = db.query(ConfigurationSoftware).filter(
        ConfigurationSoftware.configuration_id == config_id
    ).order_by(ConfigurationSoftware.install_order).all()

    response.software = config_software

    # Cache the result for 5 minutes
    Cache.set(cache_key, response, ttl=300)
    return response


@router.put("/{config_id}", response_model=ConfigurationResponse)
async def update_configuration(
    config_id: str,
    config_update: ConfigurationUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Update configuration details.
    """
    configuration = db.query(Configuration).filter(
        Configuration.id == config_id,
        Configuration.user_id == current_user.id
    ).first()

    if not configuration:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Configuration not found"
        )

    # Update fields
    if config_update.name is not None:
        configuration.name = config_update.name
    if config_update.description is not None:
        configuration.description = config_update.description
    if config_update.platform is not None:
        configuration.platform = config_update.platform
    if config_update.is_public is not None:
        configuration.is_public = config_update.is_public

    db.commit()
    db.refresh(configuration)

    # Invalidate cache
    Cache.delete(f"config:detail:{config_id}")

    return configuration


@router.delete("/{config_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_configuration(
    config_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Delete a configuration.
    """
    configuration = db.query(Configuration).filter(
        Configuration.id == config_id,
        Configuration.user_id == current_user.id
    ).first()

    if not configuration:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Configuration not found"
        )

    db.delete(configuration)
    db.commit()

    # Invalidate cache
    Cache.delete(f"config:detail:{config_id}")

    return None


@router.post("/{config_id}/clone", response_model=ConfigurationResponse, status_code=status.HTTP_201_CREATED)
async def clone_configuration(
    config_id: str,
    clone_request: ConfigurationCloneRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Clone an existing configuration.
    """
    # Get original configuration
    original = db.query(Configuration).filter(
        Configuration.id == config_id,
        Configuration.user_id == current_user.id
    ).first()

    if not original:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Configuration not found"
        )

    # Generate new access token
    access_token = generate_configuration_token()

    # Determine new name
    new_name = clone_request.new_name or f"{original.name} (Copy)"

    # Create new configuration
    new_config = Configuration(
        name=new_name,
        description=original.description,
        platform=original.platform,
        is_public=False,  # Clones are private by default
        user_id=current_user.id,
        access_token=access_token
    )

    db.add(new_config)
    db.flush()  # Get the ID

    # Clone software selections if requested
    if clone_request.include_software:
        original_software = db.query(ConfigurationSoftware).filter(
            ConfigurationSoftware.configuration_id == config_id
        ).all()

        for item in original_software:
            new_item = ConfigurationSoftware(
                configuration_id=new_config.id,
                software_id=item.software_id,
                preferred_method_id=item.preferred_method_id,
                install_order=item.install_order,
                custom_parameters=item.custom_parameters
            )
            db.add(new_item)

    db.commit()
    db.refresh(new_config)

    # Invalidate user's configuration list cache
    Cache.delete_pattern(f"config:list:user_id={current_user.id}:*")

    return new_config


@router.post("/{config_id}/token/regenerate", response_model=ConfigurationTokenResponse)
async def regenerate_token(
    config_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Regenerate access token for a configuration.
    """
    configuration = db.query(Configuration).filter(
        Configuration.id == config_id,
        Configuration.user_id == current_user.id
    ).first()

    if not configuration:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Configuration not found"
        )

    # Generate new token
    new_token = generate_configuration_token()
    configuration.access_token = new_token

    db.commit()
    db.refresh(configuration)

    return ConfigurationTokenResponse(
        access_token=configuration.access_token,
        token_expires_at=configuration.token_expires_at
    )


@router.get("/{config_id}/token", response_model=ConfigurationTokenResponse)
async def get_token(
    config_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get current access token for a configuration.
    """
    configuration = db.query(Configuration).filter(
        Configuration.id == config_id,
        Configuration.user_id == current_user.id
    ).first()

    if not configuration:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Configuration not found"
        )

    return ConfigurationTokenResponse(
        access_token=configuration.access_token,
        token_expires_at=configuration.token_expires_at
    )


# Software Selection Endpoints

@router.get("/{config_id}/software", response_model=List[ConfigurationSoftwareResponse])
async def list_configuration_software(
    config_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    List software in a configuration. Cached for 5 minutes.
    """
    # Generate cache key
    cache_key = f"config:software:{config_id}"

    # Try to get from cache
    cached_result = Cache.get(cache_key)
    if cached_result is not None:
        return cached_result

    # Verify configuration ownership
    configuration = db.query(Configuration).filter(
        Configuration.id == config_id,
        Configuration.user_id == current_user.id
    ).first()

    if not configuration:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Configuration not found"
        )

    # Get software list with details
    config_software = db.query(ConfigurationSoftware).filter(
        ConfigurationSoftware.configuration_id == config_id
    ).order_by(ConfigurationSoftware.install_order).all()

    # Cache the result for 5 minutes
    Cache.set(cache_key, config_software, ttl=300)
    return config_software


@router.post("/{config_id}/software", response_model=ConfigurationSoftwareResponse, status_code=status.HTTP_201_CREATED)
async def add_software_to_configuration(
    config_id: str,
    software_data: ConfigurationSoftwareCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Add software to a configuration.
    """
    # Verify configuration ownership
    configuration = db.query(Configuration).filter(
        Configuration.id == config_id,
        Configuration.user_id == current_user.id
    ).first()

    if not configuration:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Configuration not found"
        )

    # Verify software exists
    software = db.query(Software).filter(Software.id == software_data.software_id).first()
    if not software:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Software not found"
        )

    # Check if already added
    existing = db.query(ConfigurationSoftware).filter(
        ConfigurationSoftware.configuration_id == config_id,
        ConfigurationSoftware.software_id == software_data.software_id
    ).first()

    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Software already added to configuration"
        )

    # Create configuration software entry
    config_software = ConfigurationSoftware(
        configuration_id=config_id,
        software_id=software_data.software_id,
        preferred_method_id=software_data.preferred_method_id,
        install_order=software_data.install_order,
        custom_parameters=software_data.custom_parameters
    )

    db.add(config_software)
    db.commit()
    db.refresh(config_software)

    # Invalidate cache
    Cache.delete(f"config:detail:{config_id}")
    Cache.delete(f"config:software:{config_id}")

    return config_software


@router.delete("/{config_id}/software/{software_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_software_from_configuration(
    config_id: str,
    software_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Remove software from a configuration.
    """
    # Verify configuration ownership
    configuration = db.query(Configuration).filter(
        Configuration.id == config_id,
        Configuration.user_id == current_user.id
    ).first()

    if not configuration:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Configuration not found"
        )

    # Find and delete configuration software entry
    config_software = db.query(ConfigurationSoftware).filter(
        ConfigurationSoftware.configuration_id == config_id,
        ConfigurationSoftware.software_id == software_id
    ).first()

    if not config_software:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Software not found in configuration"
        )

    db.delete(config_software)
    db.commit()

    # Invalidate cache
    Cache.delete(f"config:detail:{config_id}")
    Cache.delete(f"config:software:{config_id}")

    return None


@router.put("/{config_id}/software/order", response_model=List[ConfigurationSoftwareResponse])
async def update_software_order(
    config_id: str,
    order_update: SoftwareOrderUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Update installation order for software in configuration.
    """
    # Verify configuration ownership
    configuration = db.query(Configuration).filter(
        Configuration.id == config_id,
        Configuration.user_id == current_user.id
    ).first()

    if not configuration:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Configuration not found"
        )

    # Update order for each software item
    for item in order_update.software_items:
        software_id = item.get('software_id')
        install_order = item.get('install_order')

        if not software_id or install_order is None:
            continue

        config_software = db.query(ConfigurationSoftware).filter(
            ConfigurationSoftware.configuration_id == config_id,
            ConfigurationSoftware.software_id == software_id
        ).first()

        if config_software:
            config_software.install_order = install_order

    db.commit()

    # Invalidate cache
    Cache.delete(f"config:detail:{config_id}")
    Cache.delete(f"config:software:{config_id}")

    # Return updated list
    updated_software = db.query(ConfigurationSoftware).filter(
        ConfigurationSoftware.configuration_id == config_id
    ).order_by(ConfigurationSoftware.install_order).all()

    return updated_software


@router.post("/{config_id}/apply-collection", response_model=List[ConfigurationSoftwareResponse], status_code=status.HTTP_201_CREATED)
async def apply_collection_to_configuration(
    config_id: str,
    apply_request: ApplyCollectionRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Apply a software collection to a configuration.
    Adds all software from the collection to the configuration.
    """
    # Verify configuration ownership
    configuration = db.query(Configuration).filter(
        Configuration.id == config_id,
        Configuration.user_id == current_user.id
    ).first()

    if not configuration:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Configuration not found"
        )

    # Verify collection exists and access
    collection = db.query(SoftwareCollection).filter(
        SoftwareCollection.id == apply_request.collection_id
    ).first()

    if not collection:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Collection not found"
        )

    # Check access to collection
    if not collection.is_public and collection.created_by != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied to this collection"
        )

    # Get software from collection
    collection_software = db.query(CollectionSoftware).filter(
        CollectionSoftware.collection_id == apply_request.collection_id
    ).order_by(CollectionSoftware.display_order).all()

    if not collection_software:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Collection is empty"
        )

    # Determine starting order
    if apply_request.starting_order is not None:
        current_order = apply_request.starting_order
    else:
        # Get max order from existing software
        max_order = db.query(func.max(ConfigurationSoftware.install_order)).filter(
            ConfigurationSoftware.configuration_id == config_id
        ).scalar()
        current_order = (max_order or -1) + 1

    # Add each software from collection
    added_software = []
    for item in collection_software:
        # Check if already added
        existing = db.query(ConfigurationSoftware).filter(
            ConfigurationSoftware.configuration_id == config_id,
            ConfigurationSoftware.software_id == item.software_id
        ).first()

        if not existing:
            # Add software to configuration
            config_software = ConfigurationSoftware(
                configuration_id=config_id,
                software_id=item.software_id,
                install_order=current_order
            )
            db.add(config_software)
            added_software.append(config_software)
            current_order += 1

    db.commit()

    # Refresh added items
    for item in added_software:
        db.refresh(item)

    # Invalidate cache
    Cache.delete(f"config:detail:{config_id}")
    Cache.delete(f"config:software:{config_id}")

    # Return all software in configuration
    all_software = db.query(ConfigurationSoftware).filter(
        ConfigurationSoftware.configuration_id == config_id
    ).order_by(ConfigurationSoftware.install_order).all()

    return all_software
