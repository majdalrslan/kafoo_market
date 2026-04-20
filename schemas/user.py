from pydantic import BaseModel, EmailStr, Field


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserCreate(BaseModel):
    # دالة لاضافة شروط احتاجها وتسهل عملية التحقق
    username: str = Field(..., min_length=3)
    email: EmailStr
    password: str = Field(..., min_length=8)


class UserOut(BaseModel):
    user_id: int
    username: str
    email: EmailStr


class Config:
    from_attributes = True


class PasswordResetReq(BaseModel):
    email: EmailStr


class PasswordResetconfirm(BaseModel):
    email: EmailStr
    code: str = Field(..., min_length=4, max_length=4)
    new_password: str = Field(..., min_length=8)


class Resend_code_req(BaseModel):
    email: EmailStr


class Token(BaseModel):
    access_token: str
    token_type: str
