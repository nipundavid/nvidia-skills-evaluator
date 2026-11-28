from fastapi import APIRouter, Depends, HTTPException, status

from app.auth import get_current_user
from app.schemas import UserCreate, UserResponse

router = APIRouter(prefix="/users", tags=["users"])

# In-memory sample data; this is intentionally not a persistent database.
_USERS: list[dict[str, str]] = [
    {"id": "user-1", "name": "Ada Lovelace", "email": "ada@example.test"},
]


@router.get("/", response_model=list[UserResponse])
def list_users(
    current_user: dict[str, str] = Depends(get_current_user),
) -> list[dict[str, str]]:
    return _USERS


@router.post(
    "/",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_user(
    payload: UserCreate,
    current_user: dict[str, str] = Depends(get_current_user),
) -> dict[str, str]:
    if any(user["email"] == payload.email for user in _USERS):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already exists",
        )

    user = {
        "id": f"user-{len(_USERS) + 1}",
        "name": payload.name,
        "email": payload.email,
    }
    _USERS.append(user)
    return user
