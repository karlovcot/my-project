from typing import Annotated
from fastapi import APIRouter, Depends, Request, status
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from my_project.schemas import (
    ArticleCreate,
    ArticleResponse,
    PetCreate,
    PetResponse,
    StatusResponse,
    UserCreate,
    UserResponse,
)
from my_project.services import ArticleService, PetService, UserService

router = APIRouter()


def get_user_service(request: Request) -> UserService:
    return request.app.state.user_service


def get_pet_service(request: Request) -> PetService:
    return request.app.state.pet_service


def get_article_service(request: Request) -> ArticleService:
    return request.app.state.article_service


async def get_session(request: Request):
    session: async_sessionmaker[AsyncSession] = request.app.state.session
    async with session.begin() as sess:
        yield sess


type UserServiceDep = Annotated[UserService, Depends(get_user_service)]
type PetServiceDep = Annotated[PetService, Depends(get_pet_service)]
type ArticleServiceDep = Annotated[ArticleService, Depends(get_article_service)]
type SessionDep = Annotated[AsyncSession, Depends(get_session)]


@router.get("/status")
def get_status() -> StatusResponse:
    return StatusResponse(status="ok")


@router.post("/signup", status_code=status.HTTP_201_CREATED)
async def signup(user: UserCreate, user_service: UserServiceDep, session: SessionDep):
    await user_service.signup(user, session)


@router.get("/users/{id}", response_model=UserResponse)
async def get_user_by_id(id: int, user_service: UserServiceDep, session: SessionDep):
    user = await user_service.get_by_id(id, session)
    return UserResponse(name=user.name, email=user.email)


@router.post("/pets", status_code=status.HTTP_201_CREATED, response_model=PetResponse)
async def create_pet(pet: PetCreate, pet_service: PetServiceDep, session: SessionDep):
    model = await pet_service.create(pet, session)
    return PetResponse(
        id=model.id, 
        name=model.name, 
        species=model.species, 
        age=model.age, 
        owner_id=model.owner_id
    )


@router.get("/pets", response_model=list[PetResponse])
async def get_all_pets(pet_service: PetServiceDep, session: SessionDep):
    pets = await pet_service.get_all(session)
    return [
        PetResponse(id=p.id, name=p.name, species=p.species, age=p.age, owner_id=p.owner_id) 
        for p in pets
    ]


@router.get("/pets/search", response_model=list[PetResponse])
async def search_pets_by_species(species: str, pet_service: PetServiceDep, session: SessionDep):
    return await pet_service.get_by_species(species, session)


@router.post("/users/{user_id}/articles", status_code=status.HTTP_201_CREATED)
async def create_article(
    user_id: int,
    body: ArticleCreate,
    service: ArticleServiceDep,
    session: SessionDep,
):
    await service.create(user_id, body, session)


@router.get("/users/{user_id}/articles", response_model=list[ArticleResponse])
async def get_all_articles(
    user_id: int,
    article_service: ArticleServiceDep,
    session: SessionDep,
):
    articles = await article_service.get_by_user(user_id, session)
    return [
        ArticleResponse(id=a.id, title=a.title, content=a.content, author_id=a.author_id)
        for a in articles
    ]


@router.get("/users/{user_id}/pets", response_model=list[PetResponse])
async def get_pets_by_user(
    user_id: int,
    pet_service: PetServiceDep,
    session: SessionDep,
):
    return await pet_service.get_by_user(user_id, session)