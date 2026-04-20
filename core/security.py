from email.mime.multipart import MIMEMultipart

from passlib.context import CryptContext
from jose import jwt
from datetime import datetime, timedelta, timezone
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


SECRET_KEY = "kafoo_super_secret_key_12345"
ALGORITHM = "HS256"

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password):
    return pwd_context.hash(password)


def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(days=1)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


# إعدادات الإرسال (يفضل وضعها في ملف .env لاحقاً)
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
SENDER_EMAIL = "majdrslan1303ok@gmail.com"  # إيميلك هنا
SENDER_PASSWORD = "ptvxjqdgksesbmni"  # كلمة سر التطبيقات هنا


def send_reset_email(target_email: str, code: str):
    # 1. تجهيز نص الرسالة
    message = MIMEMultipart()
    message["From"] = f"Kafoo Market <{SENDER_EMAIL}>"
    message["To"] = target_email
    message["Subject"] = "رمز التحقق - تطبيق كافوو"

    body = f"""
    مرحباً بك في عالم كافوو،
    لقد طلبت تغيير كلمة السر الخاصة بك.
    رمز التحقق الخاص بك هو: {code}
    
    إذا لم تطلب هذا الرمز، يرجى تجاهل هذا البريد.
    """
    message.attach(MIMEText(body, "plain", "utf-8"))

    #  عملية الاتصال بالسيرفر والإرسال
    try:
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()  # تشفير الاتصال (Security Layer)
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        server.sendmail(SENDER_EMAIL, target_email, message.as_string())
        server.quit()
        return True
    except Exception as e:
        print(f"Error sending email: {e}")
        return False
