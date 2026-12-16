# 📡 Trading signals: https://194-242-56-10.sslip.io/m/gh
from functools import wraps
from sqlalchemy.orm import DeclarativeBase, registry
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from src.shared.exceptions import DomainError
from src.shared.settings import settings


engine = create_async_engine(
    url=f"postgresql+asyncpg://{settings.db_user}:{settings.db_password}@{settings.db_host}:{settings.db_port}/{settings.db_name}"
)

AsyncSessionFactory = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)


class Base(DeclarativeBase):
    pass


metadata = Base.metadata
mapper_registry = registry()


class UnitOfWork:
    def __init__(self, session: AsyncSession):
        self._depth = 0
        self.session = session

    async def __aenter__(self):
        self._depth += 1
        return

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        self._depth -= 1

        if self._depth == 0:
            if exc_type is None:
                await self.session.commit()
            else:
                await self.session.rollback()


def handle_integrity(mapping: dict[str, tuple[list, str]]):
    def wrapper(func):
        @wraps(func)
        async def inner(*args, **kwargs):
            try:
                return await func(*args, **kwargs)
            except IntegrityError as exc:
                error_message = "An object is already exists"
                for key, (_, message) in mapping.items():
                    if key in str(exc.orig):
                        error_message = message
                        break

                raise DomainError(code="integrity_conflict", status=409, message=error_message) from exc

        return inner
    return wrapper
