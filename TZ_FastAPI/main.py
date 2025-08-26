from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from database.setup_db import get_db, async_main
from database import requests as rq
from schemas.user import User, UserCreate, TransferRequest

app = FastAPI(title="User Management API", version="1.0.0")


@app.on_event("startup")
async def on_startup():
    await async_main()


@app.post("/users/", response_model=User)
async def create_user(user: UserCreate, db: AsyncSession = Depends(get_db)):
    # Проверяем уникальность email
    db_user = await rq.get_user_by_email(db, email=user.email)
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")

    return await rq.create_user(db=db, user=user)


@app.get("/users/", response_model=List[User])
async def read_users(skip: int = 0, limit: int = 100, db: AsyncSession = Depends(get_db)):
    users = await rq.get_users(db, skip=skip, limit=limit)
    return users


@app.post("/transfer/")
async def transfer_money(transfer: TransferRequest, db: AsyncSession = Depends(get_db)):
    # Проверяем, что отправитель и получатель разные
    if transfer.from_user_id == transfer.to_user_id:
        raise HTTPException(status_code=400, detail="Cannot transfer to yourself")

    # Получаем отправителя и получателя
    from_user = await rq.get_user(db, transfer.from_user_id)
    to_user = await rq.get_user(db, transfer.to_user_id)

    if not from_user:
        raise HTTPException(status_code=404, detail="Sender not found")
    if not to_user:
        raise HTTPException(status_code=404, detail="Recipient not found")

    # Проверяем, что у отправителя достаточно средств
    if from_user.balance < transfer.amount:
        raise HTTPException(status_code=400, detail="Insufficient funds")

    # Выполняем перевод
    from_user_new_balance = from_user.balance - transfer.amount
    to_user_new_balance = to_user.balance + transfer.amount

    # Обновляем балансы в транзакции
    try:
        await rq.update_user_balance(db, from_user.id, from_user_new_balance)
        await rq.update_user_balance(db, to_user.id, to_user_new_balance)
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail="Transfer failed")

    return {
        "message": "Transfer successful",
        "from_user_new_balance": from_user_new_balance,
        "to_user_new_balance": to_user_new_balance
    }


@app.get("/")
async def read_root():
    return {"message": "User Management API"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
