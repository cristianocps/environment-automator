"""
Main API v1 router.
"""
from fastapi import APIRouter

from app.api.v1 import auth, users, software, configurations, collections

api_router = APIRouter()

# Include all v1 routers
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(software.router)
api_router.include_router(configurations.router)
api_router.include_router(collections.router)
