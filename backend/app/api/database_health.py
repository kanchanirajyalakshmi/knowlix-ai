from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.api.deps import get_db


router = APIRouter(
    prefix="/health",
    tags=["Database Health"],
)


@router.get("/database")
def database_health_check(db: Session = Depends(get_db)):
    try:
        database_name = db.execute(
            text("SELECT current_database()")
        ).scalar_one()

        return {
            "status": "healthy",
            "database": "connected",
            "database_name": database_name,
        }

    except Exception:
        raise HTTPException(
            status_code=503,
            detail={
                "status": "unhealthy",
                "database": "disconnected",
            },
        )
