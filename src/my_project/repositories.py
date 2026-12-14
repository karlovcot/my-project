from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from my_project.models import Pet, User


class UserRepository:
    def __init__(self): ...

    async def save(self, user: User, session: AsyncSession):
        session.add(user)
        await session.commit()

    async def get_by_id(self, id: int, session: AsyncSession) -> User | None:
        return await session.get(User, id)

    async def get_all(self, session: AsyncSession) -> list[User]:
        q = select(User).order_by(User.id)
        s = await session.execute(q)
        return list(s.scalars().all())

    async def get_by_email(self, email: str, session: AsyncSession) -> User | None:
        q = select(User).where(User.email == email)
        s = await session.execute(q)
        return s.scalars().first()

    async def get_by_login(self, login: str, session: AsyncSession) -> User | None:
        q = select(User).where(User.login == login)
        s = await session.execute(q)
        return s.scalars().first()

    async def exists_by_id(self, id: int, session: AsyncSession) -> bool:
        q = select(select(User).where(User.id == id).exists())
        s = await session.execute(q)
        return s.scalar_one()


class PetRepository:
    def __init__(self): ...

    async def save(self, pet: Pet, session: AsyncSession):
        session.add(pet)
        await session.commit()

    async def get_by_id(self, id: int, session: AsyncSession) -> Pet | None:
        return await session.get(Pet, id)

    async def get_all(self, session: AsyncSession) -> list[Pet]:
        q = select(Pet).order_by(Pet.id)
        s = await session.execute(q)
        return list(s.scalars().all())

    async def get_by_species(self, species: str, session: AsyncSession) -> list[Pet]:
        q = select(Pet).where(Pet.species.ilike(f"%{species}%")).order_by(Pet.id)
        s = await session.execute(q)
        return list(s.scalars().all())

    async def get_by_owner_id(self, owner_id: int, session: AsyncSession) -> list[Pet]:
        q = select(Pet).where(Pet.owner_id == owner_id).order_by(Pet.id)
        s = await session.execute(q)
        return list(s.scalars().all())