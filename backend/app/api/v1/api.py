from fastapi import APIRouter
from app.api.v1 import auth, devices, device_versions, device_files, tickets

api_router = APIRouter()

# Include routers
api_router.include_router(auth.router)
api_router.include_router(devices.router)
api_router.include_router(device_versions.router)
api_router.include_router(device_files.router)
api_router.include_router(tickets.router)

