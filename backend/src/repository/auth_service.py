# backend/src/repository/AuthService.py

import uuid
from datetime import datetime, timezone, timedelta
from sqlalchemy import select
from backend.src.database import new_async_session
from backend.src.models.pending_reg import PendingRegistration

class AuthService:
    @staticmethod
    async def send_code(phone: str, name: str, method: str = "sms") -> str:
        """
        Создает сессию подтверждения и возвращает session_id.
        Метод по умолчанию - sms.
        """
        code = AuthService.gen_code()
        session_id = str(uuid.uuid4())

        async with new_async_session() as session:
            # Создаем новую сессию подтверждения
            reg = PendingRegistration(
                id=session_id,
                name=name,
                phone=phone,
                code=code,
                method=method,
                attempts=0,
                last_sent_at=datetime.now(timezone.utc)
            )
            session.add(reg)
            await session.commit()

        # Здесь можно интегрировать реальную отправку:
        if method == "sms":
            print(f"[FAKE SMS] Отправляем на {phone}: код {code}")
        elif method == "telegram":
            print(f"[FAKE Telegram] Для {phone}: код {code}")

        return session_id

    @staticmethod
    def gen_code() -> str:
        """
        Генерация 6-значного числового кода для подтверждения.
        """
        return str(uuid.uuid4().int)[:6]

    @staticmethod
    async def verify_code(session_id: str, code: str) -> bool:
        """
        Проверка кода по session_id.
        """
        async with new_async_session() as session:
            reg = await session.get(PendingRegistration, session_id)
            if not reg:
                return False

            if reg.code != code:
                reg.attempts += 1
                await session.commit()
                return False

            # Всё ок, удаляем сессию
            await session.delete(reg)
            await session.commit()
            return True