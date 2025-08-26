from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from database.models import User
from schemas.user import UserCreate

async def get_user(db: AsyncSession, user_id: int):
    result = await db.execute(select(User).where(User.id == user_id))
    return result.scalar_one_or_none()

async def get_user_by_email(db: AsyncSession, email: str):
    result = await db.execute(select(User).where(User.email == email))
    return result.scalar_one_or_none()

async def get_users(db: AsyncSession, skip: int = 0, limit: int = 100):
    result = await db.execute(select(User).offset(skip).limit(limit))
    return result.scalars().all()

async def create_user(db: AsyncSession, user: UserCreate):
    db_user = User(name=user.name, email=user.email, balance=user.balance)
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)
    return db_user

async def update_user_balance(db: AsyncSession, user_id: int, new_balance: float):
    user = await get_user(db, user_id)
    if user:
        user.balance = new_balance
        await db.commit()
        await db.refresh(user)
    return user