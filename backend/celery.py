import os
from celery import Celery

# ① به Celery بگو تنظیمات Django کجاست
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')

# ② یه instance از Celery بساز — اسمش رو 'backend' می‌ذاریم (اسم پروژه)
app = Celery('backend')

# ③ تنظیمات Celery رو از settings.py بخون
#    namespace='CELERY' یعنی فقط متغیرهایی که با CELERY_ شروع می‌شن
app.config_from_object('django.conf:settings', namespace='CELERY')

# ④ خودکار taskها رو از تمام appهای Django پیدا کن
#    یعنی هر فایل tasks.py توی هر app رو اسکن کن
app.autodiscover_tasks()
