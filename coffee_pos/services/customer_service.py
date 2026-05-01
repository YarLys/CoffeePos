from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from models import Client, ClientStatus
from schemas import CustomerCreateDto, CustomerUpdateDto, CustomerResponseDto
from exceptions import ClientNotFoundException


class CustomerService:
    async def get_all(self, db: AsyncSession) -> list[CustomerResponseDto]:
        result = await db.execute(select(Client).order_by(Client.id))
        clients = result.scalars().all()
        return [
            CustomerResponseDto(
                id=c.id,
                full_name=c.full_name,
                phone=c.phone,
                bonus_balance=c.bonus_balance,
                status=c.status.value,
            )
            for c in clients
        ]

    async def get_by_phone(self, phone: str, db: AsyncSession) -> CustomerResponseDto:
        result = await db.execute(select(Client).where(Client.phone == phone))
        client = result.scalars().first()
        if not client:
            raise ClientNotFoundException(f"Клиент с телефоном {phone} не найден")
        return CustomerResponseDto(
            id=client.id,
            full_name=client.full_name,
            phone=client.phone,
            bonus_balance=client.bonus_balance,
            status=client.status.value,
        )

    async def get_by_id(self, client_id: int, db: AsyncSession) -> CustomerResponseDto:
        result = await db.execute(select(Client).where(Client.id == client_id))
        client = result.scalars().first()
        if not client:
            raise ClientNotFoundException(f"Клиент с ID {client_id} не найден")
        return CustomerResponseDto(
            id=client.id,
            full_name=client.full_name,
            phone=client.phone,
            bonus_balance=client.bonus_balance,
            status=client.status.value,
        )

    async def create(self, dto: CustomerCreateDto, db: AsyncSession) -> CustomerResponseDto:
        # Check phone uniqueness
        result = await db.execute(select(Client).where(Client.phone == dto.phone))
        existing = result.scalars().first()
        if existing:
            raise ValueError(f"Клиент с телефоном {dto.phone} уже существует")

        client = Client(
            full_name=dto.full_name,
            phone=dto.phone,
            bonus_balance=0.0,
            status=ClientStatus.ACTIVE,
        )
        db.add(client)
        await db.commit()
        await db.refresh(client)
        return CustomerResponseDto(
            id=client.id,
            full_name=client.full_name,
            phone=client.phone,
            bonus_balance=client.bonus_balance,
            status=client.status.value,
        )

    async def update(
        self, client_id: int, dto: CustomerUpdateDto, db: AsyncSession
    ) -> CustomerResponseDto:
        result = await db.execute(select(Client).where(Client.id == client_id))
        client = result.scalars().first()
        if not client:
            raise ClientNotFoundException(f"Клиент с ID {client_id} не найден")

        if dto.full_name is not None:
            client.full_name = dto.full_name
        if dto.status is not None:
            client.status = ClientStatus(dto.status.upper())

        db.add(client)
        await db.commit()
        await db.refresh(client)
        return CustomerResponseDto(
            id=client.id,
            full_name=client.full_name,
            phone=client.phone,
            bonus_balance=client.bonus_balance,
            status=client.status.value,
        )

    async def add_bonus(
        self, client_id: int, amount: float, db: AsyncSession
    ) -> CustomerResponseDto:
        result = await db.execute(select(Client).where(Client.id == client_id))
        client = result.scalars().first()
        if not client:
            raise ClientNotFoundException(f"Клиент с ID {client_id} не найден")
        if amount <= 0:
            raise ValueError("Сумма начисления должна быть положительной")

        client.bonus_balance += amount
        db.add(client)
        await db.commit()
        await db.refresh(client)
        return CustomerResponseDto(
            id=client.id,
            full_name=client.full_name,
            phone=client.phone,
            bonus_balance=client.bonus_balance,
            status=client.status.value,
        )
