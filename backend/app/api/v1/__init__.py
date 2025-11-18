from fastapi import APIRouter
from app.api.v1.endpoints import auth, users, channels, analytics, personas, recommendations, competitors, calendar, ab_tests, export

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(users.router, prefix="/users", tags=["Users"])
api_router.include_router(channels.router, prefix="/channels", tags=["Channels"])
api_router.include_router(analytics.router, prefix="/analytics", tags=["Analytics"])
api_router.include_router(personas.router, prefix="/personas", tags=["Personas"])
api_router.include_router(recommendations.router, prefix="/recommendations", tags=["Recommendations"])
api_router.include_router(competitors.router, prefix="/competitors", tags=["Competitors"])
api_router.include_router(calendar.router, prefix="/calendar", tags=["Calendar"])
api_router.include_router(ab_tests.router, prefix="/ab-tests", tags=["A/B Tests"])
api_router.include_router(export.router, prefix="/export", tags=["Export"])
