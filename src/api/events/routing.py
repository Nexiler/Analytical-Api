from fastapi import APIRouter

router = APIRouter()


@router.get("/")
def real_events():
    return {"items": [1, 2, 3, 4, 5]}
