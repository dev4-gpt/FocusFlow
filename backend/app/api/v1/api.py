from fastapi import APIRouter
from .endpoints import auth, users, agents, journal, astrology, numerology

api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(users.router, prefix="/users", tags=["Users"])
api_router.include_router(agents.router, prefix="/agents", tags=["Agents"])
api_router.include_router(journal.router, prefix="/journal", tags=["Journal"])
api_router.include_router(astrology.router, prefix="/astrology", tags=["Astrology"])
api_router.include_router(numerology.router, prefix="/numerology", tags=["Numerology"])
