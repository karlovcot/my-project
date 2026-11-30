from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from my_project.models import Pet, User, UserRole
from my_project.repositories import PetRepository, UserRepository
from my_project.schemas import PetCreate, UserCreate


class UserService:
    def __init__(self, user_repository: UserRepository):
        self.__user_repository = user_repository

    async def signup(self, user: UserCreate, session: AsyncSession) -> User:
        if await self.__user_repository.get_by_email(user.email, session):
            raise HTTPException(status.HTTP_400_BAD_REQUEST, detail="Email already exists")
        if await self.__user_repository.get_by_login(user.login, session):
            raise HTTPException(status.HTTP_400_BAD_REQUEST, detail="Login already exists")

        all_users = await self.__user_repository.get_all(session)
        role = UserRole.ADMIN if len(all_users) == 0 else UserRole.USER

        model = User(
            login=user.login,
            name=user.name,
            role=role,
            email=user.email,
            password=user.password,
        )
        await self.__user_repository.save(model, session)
        return model

    async def get_by_id(self, id: int, session: AsyncSession) -> User:
        model = await self.__user_repository.get_by_id(id, session)
        if model is None:
            raise HTTPException(
                status.HTTP_404_NOT_FOUND, detail="User was not found"
            )
        return model

    async def get_all(self, session: AsyncSession) -> list[User]:
        return await self.__user_repository.get_all(session)


class PetService:
    def __init__(self, pet_repository: PetRepository, user_repository: UserRepository):
        self.__pet_repository = pet_repository
        self.__user_repository = user_repository

    async def create(self, pet_data: PetCreate, session: AsyncSession) -> Pet:
        owner = await self.__user_repository.get_by_id(pet_data.owner_id, session)
        if owner is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Owner not found")

        pet = Pet(
            name=pet_data.name,
            species=pet_data.species,
            age=pet_data.age,
            owner_id=pet_data.owner_id,
        )
        await self.__pet_repository.save(pet, session)
        return pet

    async def get_all(self, session: AsyncSession) -> list[Pet]:
        return await self.__pet_repository.get_all(session)

    #ДЗ
    async def get_by_species(self, species: str, session: AsyncSession) -> list[Pet]:
        return await self.__pet_repository.get_by_species(species, session)