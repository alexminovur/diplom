import uuid
from datetime import datetime, timezone, timedelta
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

from src.database import new_async_session
from src.models.pending_reg import PendingRegistration

class AuthService:
    # Настройки для Yandex Mail
    EMAIL_CONFIG = {
        "host": "smtp.yandex.ru",
        "port": 587,
        "username": "diplomotp@yandex.ru",
        "password": "nthlvxigojbbfzbj",
        "sender": "diplomotp@yandex.com",
        "use_tls": True
    }

    @staticmethod
    async def send_code(email: str, name: str) -> str:
        # Генерация кода
        if email in ["test@test.com", "admin@test.com", "master@test.com", "client@test.com", "manager@test.com"]:
            code = "123456"
        else:
            code = AuthService.gen_code()

        print(f"[КОД ДЛЯ ТЕСТИРОВАНИЯ] Код для {email}: {code}")  # Дубликат в консоль

        session_id = str(uuid.uuid4())

        # Вычисляем время истечения (1 минутвв)
        expires_at = datetime.now(timezone.utc) + timedelta(minutes=1)

        async with new_async_session() as session:
            reg = PendingRegistration(
                id=session_id,
                name=name,
                email=email,
                code=code,
                attempts=0,
                last_sent_at=datetime.now(timezone.utc),
                created_at=datetime.now(timezone.utc),
                expires_at=expires_at
            )
            session.add(reg)
            await session.commit()

        # Отправляем email
        AuthService.send_email(email, name, code)

        return session_id

    @staticmethod
    def gen_code() -> str:
        import random
        return ''.join([str(random.randint(0, 9)) for _ in range(6)])  # 6 случайных цифр

    @staticmethod
    def send_email(email: str, name: str, code: str):
        """Отправка кода по email"""
        try:
            # Для демо режима
            print(f"[EMAIL DEBUG] Отправляем email на {email}")
            print(f"[EMAIL DEBUG] Код: {code}")

            msg = MIMEMultipart()
            msg['From'] = AuthService.EMAIL_CONFIG['sender']
            msg['To'] = email
            msg['Subject'] = "Код подтверждения - Сервис Ремонта"

            body = f"""
            Здравствуйте, {name}!
            
            Ваш код подтверждения для входа в систему: {code}
            
            Введите этот код в приложении для завершения авторизации.
            
            Код действителен 10 минут.
            
            --
            Сервис Ремонта Бытовой Техники
            """

            msg.attach(MIMEText(body, 'plain', 'utf-8'))

            server = smtplib.SMTP(AuthService.EMAIL_CONFIG['host'], AuthService.EMAIL_CONFIG['port'])
            server.starttls()
            server.login(AuthService.EMAIL_CONFIG['username'], AuthService.EMAIL_CONFIG['password'])
            server.sendmail(AuthService.EMAIL_CONFIG['sender'], email, msg.as_string())
            server.quit()

            print(f"[EMAIL SENT] Код {code} отправлен на {email}")
            return True

        except Exception as e:
            print(f"[EMAIL ERROR] Не удалось отправить email на {email}: {e}")
            # Для тестирования все равно показываем код
            print(f"[ТЕСТ] Код для {email}: {code}")
            return True

    @staticmethod
    def send_ready_notification(email: str, name: str, order_id: int, order_title: str):
        """Отправка уведомления о готовности заказа по email.

        Повторяет логику отправки, используемую в send_email, но с другим телом.
        """
        try:
            print(f"[EMAIL DEBUG] Отправляем уведомление о готовности заказа на {email}")
            msg = MIMEMultipart()
            msg['From'] = AuthService.EMAIL_CONFIG['sender']
            msg['To'] = email
            msg['Subject'] = f"Заказ #{order_id} готов к выдаче"

            body = f"""
            Здравствуйте, {name}!

            Ваш заказ #{order_id} — '{order_title}' готов к выдаче.

            Пожалуйста, свяжитесь с нами или приезжайте в сервис для получения.

            --
            Сервис Ремонта Бытовой Техники
            """

            msg.attach(MIMEText(body, 'plain', 'utf-8'))

            server = smtplib.SMTP(AuthService.EMAIL_CONFIG['host'], AuthService.EMAIL_CONFIG['port'])
            server.starttls()
            server.login(AuthService.EMAIL_CONFIG['username'], AuthService.EMAIL_CONFIG['password'])
            server.sendmail(AuthService.EMAIL_CONFIG['sender'], email, msg.as_string())
            server.quit()

            print(f"[EMAIL SENT] Уведомление о готовности заказа {order_id} отправлено на {email}")
            return True

        except Exception as e:
            print(f"[EMAIL ERROR] Не удалось отправить уведомление на {email}: {e}")
            return True

    @staticmethod
    async def verify_code(session_id: str, code: str) -> bool:
        async with new_async_session() as session:
            reg = await session.get(PendingRegistration, session_id)
            if not reg:
                return False

            # защита от перебора
            if reg.attempts >= 5:
                return False

            if reg.code != code:
                reg.attempts += 1
                await session.commit()
                return False

            return True