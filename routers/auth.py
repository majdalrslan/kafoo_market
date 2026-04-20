# استيرادات عامة
import random
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
# الاستيرادات من ملفات مشروع الأخرى من أجل تنظيم العمل

from core.database import get_db
from core.security import verify_password, create_access_token, get_password_hash, send_reset_email
from models.user import User
from schemas.user import UserLogin, Token, UserCreate, UserOut, PasswordResetconfirm, PasswordResetReq, Resend_code_req

router = APIRouter(
    prefix="/api/auth",
    tags=["Authentication"]
)


@router.post("/forget_password_request")
def req_reset_code(data: PasswordResetReq, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == data.email).first()
    if not user:
        raise HTTPException(
            status_code=404, detail="هذا البريد غير مسجل لدينا")

    generated_code = str(random.randint(1000, 9999))
    user.reset_code = generated_code
    db.commit()
    email_status = send_reset_email(data.email, generated_code)
    if not email_status:
        raise HTTPException(
            status_code=500, detail="فشل في ارسال البريد الالكتروني")
    db.refresh(user)
    return {"message": "تم ارسال رمز التحقق الي البريد الكترويني بنجاح"}


@router.post("/verify_and_reset")
def verfiy_and_reset(data: PasswordResetconfirm, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == data.email).first()
    if not user or user.reset_code != data.code:
        raise HTTPException(
            status_code=400, detail="الرمز غير صحيح أو البريد غير مسجل")

    new_hashed_pwd = get_password_hash(data.new_password)
    user.hashed_password = new_hashed_pwd
    user.reset_code = None
    db.commit()
    return {"message": "تم تحديث كلمة المرور بنجاح"}
# --- الخطوة 3: إعادة إرسال الرمز ---


@router.post("/resend-code")
def resend_code(data: Resend_code_req, db: Session = Depends(get_db)):
    # 1. البحث عن المستخدم في قاعدة البيانات
    user = db.query(User).filter(User.email == data.email).first()

    # 2. حماية أمنية: لا نخبر المخترق إذا كان الإيميل موجوداً أم لا
    # ولكن هنا بما أنها عملية استعادة، سنخبر المستخدم إذا كان الإيميل خاطئاً
    if not user:
        raise HTTPException(
            status_code=404, detail="هذا البريد غير مسجل لدينا")

    # 3. توليد رمز جديد (4 أرقام)
    new_generated_code = str(random.randint(1000, 9999))

    # 4. تحديث الرمز القديم في قاعدة البيانات بالرمز الجديد
    user.reset_code = new_generated_code
    db.commit()

    # 5. إرسال البريد الحقيقي باستخدام الدالة التي أنشأناها في core.security
    email_status = send_reset_email(user.email, new_generated_code)

    if not email_status:
        raise HTTPException(
            status_code=500, detail="فشل في إعادة إرسال البريد الإلكتروني")

    return {"message": "تم إعادة إرسال رمز جديد إلى بريدك الإلكتروني"}


@router.post("/signup", response_model=UserOut)
def signup(user_data: UserCreate, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.email == user_data.email).first()
    if db_user:
        raise HTTPException(
            status_code=400, detail="البريد الألكتروني مسجل بالفعل")

    hashed_pwd = get_password_hash(user_data.password)

    new_user = User(
        username=user_data.username,
        email=user_data.email,
        hashed_password=hashed_pwd
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


@router.post("/login", response_model=Token)
def login(user_credentials: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == user_credentials.email).first()

    if not user or not verify_password(user_credentials.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="البريد الألكتروني أو كلمة المرور غير صحيحة"

        )

    access_token = create_access_token(data={"sub": user.email})
    return {"access_token": access_token, "token_type": "bearer"}
