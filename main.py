# هذا ملف   يمثل  نقطة الدخول لتطبيق  يمكنني اضافة  المسارات والوظائف وربطها لكي يعمل النظام ويبقى الكود نظيف.
from fastapi import FastAPI
from core.database import engine, Base
from routers import auth
import models.user

# انشاء قاعدة بيانات وينشى الجداول في القاعدة بالاعتماد النماذج في models
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Kafoo Market API")
# اضافة مسار المصادقةالى التطبيق للسماح للمستخدمين بتسجيل الدخول والحصول على رموز الوصول
app.include_router(auth.router)


@app.get("/")
def root():
    return {"message": "مرحبا بكم في تطبيق كافو ماركت"}
