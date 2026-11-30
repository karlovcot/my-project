from typing import Annotated

from fastapi import APIRouter, Depends, Request, status
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from my_project.schemas import (
    PetCreate,
    PetResponse,
    StatusResponse,
    UserCreate,
    UserResponse,
)
from my_project.services import PetService, UserService

router = APIRouter()


def get_user_service(request: Request) -> UserService:
    return request.app.state.user_service

def get_pet_service(request: Request) -> PetService:
    return request.app.state.pet_service

async def get_session(request: Request):
    session: async_sessionmaker[AsyncSession] = request.app.state.session
    async with session.begin() as sess:
        yield sess

type UserServiceDep = Annotated[UserService, Depends(get_user_service)]
type PetServiceDep = Annotated[PetService, Depends(get_pet_service)]
type SessionDep = Annotated[AsyncSession, Depends(get_session)]


@router.get("/status")
def get_status() -> StatusResponse:
    return StatusResponse(status="ok")


@router.post("/signup", status_code=status.HTTP_201_CREATED)
async def signup(user: UserCreate, user_service: UserServiceDep, session: SessionDep):
    await user_service.signup(user, session)


@router.get("/users/{id}")
async def get_user_by_id(
    id: int, user_service: UserServiceDep, session: SessionDep
) -> UserResponse:
    user = await user_service.get_by_id(id, session)
    return UserResponse(name=user.name, email=user.email)


@router.post("/pets", status_code=status.HTTP_201_CREATED)
async def create_pet(pet: PetCreate, pet_service: PetServiceDep, session: SessionDep):
    await pet_service.create(pet, session)


@router.get("/pets", response_model=list[PetResponse])
async def get_all_pets(pet_service: PetServiceDep, session: SessionDep):
    return await pet_service.get_all(session)


#ДЗ
@router.get("/pets/search", response_model=list[PetResponse])
async def search_pets_by_species(
    species: str, pet_service: PetServiceDep, session: SessionDep
):
    return await pet_service.get_by_species(species, session)