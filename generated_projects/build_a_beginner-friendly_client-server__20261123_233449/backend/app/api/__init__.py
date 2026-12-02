from fastapi import APIRouter
from .calculate import router as calculate_router

router = APIRouter()
router.include_router(calculate_router, prefix="/api", tags=["calculator"])