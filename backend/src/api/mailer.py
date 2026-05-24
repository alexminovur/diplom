# import os
# import logging
# from email.message import EmailMessage
# import smtplib
# from typing import Optional
#
# logger = logging.getLogger(__name__)
#
# SMTP_HOST = os.environ.get("SMTP_HOST")
# SMTP_PORT = int(os.environ.get("SMTP_PORT", "587"))
# SMTP_USER = os.environ.get("SMTP_USER")
# SMTP_PASS = os.environ.get("SMTP_PASS")
# SMTP_FROM = os.environ.get("SMTP_FROM", SMTP_USER)
#
#
# def send_ready_email(to_email: str, order_id: int, order_title: str, client_name: Optional[str] = None) -> None:
#     """Send a simple readiness notification to the client.
#
#     If SMTP not configured, logs the message instead of raising.
#     """
#     subject = f"Ваш заказ #{order_id} готов к выдаче"
#     name_part = f"{client_name}, " if client_name else ""
#     body = f"{name_part}ваш заказ '{order_title}' (#{order_id}) готов к выдаче. Пожалуйста, свяжитесь с нами для получения."
#
#     if not SMTP_HOST or not SMTP_USER or not SMTP_PASS:
#         # SMTP not configured — log the email and return
#         logger.info("SMTP not configured, email suppressed. To: %s, Subject: %s, Body: %s", to_email, subject, body)
#         return
#
#     msg = EmailMessage()
#     msg["Subject"] = subject
#     msg["From"] = SMTP_FROM
#     msg["To"] = to_email
#     msg.set_content(body)
#
#     try:
#         with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=10) as s:
#             s.starttls()
#             s.login(SMTP_USER, SMTP_PASS)
#             s.send_message(msg)
#         logger.info("Sent ready email to %s for order %s", to_email, order_id)
#     except Exception as e:
#         logger.exception("Failed to send email to %s: %s", to_email, e)
#         # Don't re-raise — endpoint should be tolerant in dev env
#
