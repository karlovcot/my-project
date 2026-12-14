from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from my_project.models import Article, Pet, User, UserRole
from my_project.repositories import PetRepository, UserRepository
from my_project.schemas import ArticleCreate, PetCreate, PetResponse, UserCreate

class UserService:
    def __init__(self, user_repository: UserRepository):
        self.__user_repository = user_repository

    async def signup(self, user: UserCreate, session: AsyncSession) -> User:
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
            raise HTTPException(status.HTTP_404_NOT_FOUND, detail="User was not found")
        return model

class ArticleService:
    def __init__(self, user_repository: UserRepository):
        self.__user_repository = user_repository

    async def create(self, user_id: int, body: ArticleCreate, session: AsyncSession) -> Article:
        user_exists = await self.__user_repository.exists_by_id(user_id, session)
        if not user_exists:
            raise HTTPException(status.HTTP_404_NOT_FOUND, detail="User was not found")
        
        model = Article(
            title=body.title,
            content=body.content,
            author_id=user_id
        )
        session.add(model)
        await session.commit()
        return model

    async def get_by_user(self, user_id: int, session: AsyncSession) -> list["Article"]:
        user_exists = await self.__user_repository.exists_by_id(user_id, session)
        if not user_exists:
            raise HTTPException(status.HTTP_404_NOT_FOUND, detail="User was not found")
        
        from sqlalchemy import select
        from my_project.models import Article
        
        q = select(Article).where(Article.author_id == user_id).order_by(Article.id)
        s = await session.execute(q)
        return list(s.scalars().all())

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

    async def get_by_species(self, species: str, session: AsyncSession) -> list[Pet]:
        return await self.__pet_repository.get_by_species(species, session)

    async def get_by_user(self, user_id: int, session: AsyncSession) -> list[PetResponse]:
        user = await self.__user_repository.get_by_id(user_id, session)
        if user is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, detail="User was not found")
        pets = await self.__pet_repository.get_by_owner_id(user_id, session)
        return [
            PetResponse(id=p.id, name=p.name, species=p.species, age=p.age, owner_id=p.owner_id)
            for p in pets
        ]
        
        pets = await user.awaitable_attrs.pets
        return [
            PetResponse(id=p.id, name=p.name, species=p.species, age=p.age, owner_id=p.owner_id)
            for p in pets
        ]