import smtplib
import uuid
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional
import random


class OTPService:
    """Сервис для отправки одноразовых кодов"""

    def __init__(self):
        # Настройки для email
        self.email_config = {
            "host": "smtp.gmail.com",
            "port": 587,
            "username": "your_email@gmail.com",  # Заменить на реальные данные
            "password": "your_app_password",  # App password для Gmail
            "sender": "your_email@gmail.com",
            "use_tls": True
        }

        # Настройки для SMS (заглушки)
        self.sms_config = {
            "provider": "fake",  # "twilio", "sms_ru", "fake"
            "api_key": "your_api_key"
        }

    def generate_code(self, length: int = 6) -> str:
        """Генерация кода подтверждения"""
        return ''.join(random.choices('0123456789', k=length))

    def send_email_code(self, to_email: str, code: str) -> bool:
        """Отправка кода по email"""
        try:
            if self.email_config["provider"] == "fake":
                # Для демо - просто печатаем в консоль
                print(f"ДЕМО EMAIL: Код {code} отправлен на {to_email}")
                return True

            # Реальная отправка
            msg = MIMEMultipart()
            msg['From'] = self.email_config['sender']
            msg['To'] = to_email
            msg['Subject'] = "Код подтверждения"

            body = f"""
            Ваш код подтверждения: {code}

            Код действителен 10 минут.

            Если вы не запрашивали код, проигнорируйте это сообщение.
            """

            msg.attach(MIMEText(body, 'plain', 'utf-8'))

            server = smtplib.SMTP(self.email_config['host'], self.email_config['port'])
            if self.email_config.get('use_tls'):
                server.starttls()
            server.login(self.email_config['username'], self.email_config['password'])
            server.sendmail(self.email_config['sender'], to_email, msg.as_string())
            server.quit()

            return True

        except Exception as e:
            print(f"Ошибка отправки email: {e}")
            return False

    def send_sms_code(self, phone: str, code: str) -> bool:
        """Отправка кода по SMS"""
        # Для демо всегда возвращаем True
        print(f"ДЕМО SMS: Код {code} отправлен на {phone}")
        return True

        # Реальные провайдеры:
        # 1. Twilio
        # from twilio.rest import Client
        # client = Client(account_sid, auth_token)
        # message = client.messages.create(
        #     body=f"Ваш код: {code}",
        #     from_="+1234567890",
        #     to=phone
        # )

        # 2. SMS.ru
        # import requests
        # response = requests.post("https://sms.ru/sms/send", {
        #     "api_id": "your_api_key",
        #     "to": phone,
        #     "text": f"Код: {code}"
        # })

        # return response.status_code == 200

    def send_code(self, phone: str, email: Optional[str], method: str) -> bool:
        """Универсальная отправка кода выбранным способом"""
        code = self.generate_code()

        if method == "email" and email:
            return self.send_email_code(email, code)
        elif method == "sms":
            return self.send_sms_code(phone, code)
        else:
            # По умолчанию SMS
            return self.send_sms_code(phone, code)


# Глобальный экземпляр сервиса
otp_service = OTPService()
