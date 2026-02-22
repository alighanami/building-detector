<p align="center">
  <img src="https://img.shields.io/badge/Python-3.13-blue?logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/Django-5.2-green?logo=django&logoColor=white" />
  <img src="https://img.shields.io/badge/PostgreSQL-16-blue?logo=postgresql&logoColor=white" />
  <img src="https://img.shields.io/badge/PostGIS-3.6-blue?logo=postgis&logoColor=white" />
  <img src="https://img.shields.io/badge/Celery-5.6-green?logo=celery&logoColor=white" />
  <img src="https://img.shields.io/badge/Redis-5.0-red?logo=redis&logoColor=white" />
  <img src="https://img.shields.io/badge/PyTorch-2.10-orange?logo=pytorch&logoColor=white" />
  <img src="https://img.shields.io/badge/DRF-REST%20API-red?logo=django&logoColor=white" />
</p>

# 🏗️ Building Detector — تشخیص هوشمند نوع ساختمان

**سیستم تشخیص نوع ساختمان با هوش مصنوعی** — یک تصویر ساختمان آپلود کنید و سیستم به‌صورت خودکار نوع آن را با مدل یادگیری عمیق (ResNet18) تشخیص می‌دهد. تمام پردازش‌ها به‌صورت غیرهمزمان توسط Celery Worker انجام می‌شوند.

> پروژه Full-Stack Django که توانایی‌های مهندسی بک‌اند، یادگیری ماشین، پردازش غیرهمزمان و پایگاه‌داده فضایی را نشان می‌دهد.

---

## 📸 دمو

```
آپلود تصویر → Django API → Celery Worker → مدل ML (ResNet18) → نتیجه
```

| مرحله | توضیح |
|-------|-------|
| 📤 آپلود | کاربر تصویر را روی صفحه وب می‌اندازد (Drag & Drop) |
| ⚡ غیرهمزمان | تسک Celery به‌صورت خودکار در پس‌زمینه شروع می‌شود |
| 🤖 هوش مصنوعی | مدل ResNet18 نوع ساختمان را تشخیص می‌دهد |
| ✅ نتیجه | نوع ساختمان + درصد اطمینان + احتمال هر کلاس از طریق API برگردانده می‌شود |

### نتایج دسته‌بندی

| کلاس | دقت | اطمینان |
|------|-----|---------|
| 🏛️ ساختمان تاریخی | ✅ ۱۰۰٪ | ۸۳–۹۳٪ |
| 🏢 اداری مدرن | ✅ ۱۰۰٪ | ۹۷.۸٪ |
| 🏗️ برج مسکونی | ✅ ۱۰۰٪ | ۹۸.۴٪ |

> **دقت Validation مدل: ۱۰۰٪** (۱۰ دور آموزش، Transfer Learning با ResNet18)

---

## 🏛️ معماری سیستم

```
┌─────────────┐     ┌──────────────┐     ┌─────────────┐
│   فرانت‌اند  │────▶│  Django API  │────▶│   Redis     │
│  (HTML/JS)  │◀────│  (DRF)       │     │  (Broker)   │
└─────────────┘     └──────┬───────┘     └──────┬──────┘
                           │                     │
                    ┌──────▼───────┐     ┌──────▼──────┐
                    │ PostgreSQL   │     │   Celery    │
                    │  + PostGIS   │     │   Worker    │
                    └──────────────┘     └──────┬──────┘
                                                │
                                        ┌──────▼──────┐
                                        │  PyTorch    │
                                        │  ResNet18   │
                                        └─────────────┘
```

### جریان داده

```
۱. POST /api/building-images/           →  تصویر در DB و Media ذخیره می‌شود
۲. تسک Celery از طریق Redis ارسال       →  process_building_image(id)
۳. Worker مدل ML را لود می‌کند (lazy)    →  استنتاج با ResNet18
۴. نتیجه در PostgreSQL ذخیره            →  status='completed'
۵. GET /api/building-images/{id}/status/ →  کلاینت نتیجه را دریافت می‌کند
```

---

## 🚀 قابلیت‌ها

### بک‌اند و API
- **API مبتنی بر REST** با Django REST Framework — شامل ViewSet، Serializer و Router
- **احراز هویت JWT** با SimpleJWT — رفرش و چرخش خودکار توکن
- **پشتیبانی CORS** برای اتصال فرانت‌اند جداگانه
- **اعتبارسنجی ورودی** — محدودیت حجم فایل (۱۰MB)، فرمت مجاز (JPG/PNG/WebP)، فرمت کد ساختمان با regex
- **بهینه‌سازی کوئری** — استفاده از `select_related`، `annotate` با `Count`، ایندکس‌های سفارشی
- **فیلتر پیشرفته** — `?status=completed&building=3`

### پایگاه‌داده
- **PostgreSQL 16** با افزونه فضایی **PostGIS 3.6**
- **فیلدهای GIS** — فیلد `MultiPolygonField` با SRID 4326 برای ذخیره هندسه ساختمان‌های شناسایی‌شده
- **ایندکس‌های سفارشی** — ایندکس status، ایندکس ترکیبی status+date، ایندکس ترکیبی building+date
- **کوئری‌های بهینه** تأیید‌شده با EXPLAIN ANALYZE

### پردازش غیرهمزمان
- **Celery 5.6** با **Redis** به‌عنوان Message Broker و Result Backend
- **بارگذاری تنبل مدل (Lazy Loading)** — مدل ML یک‌بار در هر Worker لود شده و در تسک‌های بعدی دوباره استفاده می‌شود
- **ردیابی وضعیت** — مسیر `pending → processing → completed/failed`
- **مدیریت خطا** — تسک‌های شکست‌خورده جزئیات خطا را در دیتابیس ذخیره می‌کنند
- **پردازش مجدد** — امکان اجرای دوباره ML با `POST /api/building-images/{id}/reprocess/`

### یادگیری ماشین
- **ResNet18** با Transfer Learning (پیش‌آموزش روی ImageNet با ۱.۲ میلیون تصویر)
- **دسته‌بندی ۳ کلاسه**: ساختمان تاریخی، اداری مدرن، برج مسکونی
- **افزایش داده (Data Augmentation)** — ۳۱ تصویر اصلی → ۳۰۰ تصویر با ۱۱ روش مختلف (چرخش، آینه، روشنایی، کنتراست، برش، محوسازی، واضح‌سازی)
- **پیکربندی آموزش**: ۱۰ دور (Epoch)، بهینه‌ساز Adam، تابع هزینه CrossEntropyLoss، تقسیم ۸۰/۲۰ آموزش/اعتبارسنجی
- **حجم مدل**: ۴۳ مگابایت (چک‌پوینت `.pth` همراه با نام کلاس‌ها)
- **زمان استنتاج**: حدود ۶ ثانیه روی CPU

### فرانت‌اند دمو
- **صفحه تکی HTML** با قابلیت کشیدن و رها کردن (Drag & Drop)
- **بررسی لحظه‌ای وضعیت** — هر ۲ ثانیه وضعیت پردازش چک می‌شود (Polling)
- **نوار احتمال بصری** — نمایش گرافیکی درصد اطمینان هر کلاس
- **تم تیره** با طراحی Glassmorphism
- **بدون وابستگی خارجی** — فقط HTML/CSS/JavaScript خالص

---

## 📁 ساختار پروژه

```
building-detector/
│
├── manage.py                    # مدیریت پروژه Django
├── README.md                    # همین فایل
│
├── backend/                     # تنظیمات اصلی پروژه Django
│   ├── settings.py              # پیکربندی DB, Celery, JWT, CORS, PostGIS
│   ├── celery.py                # پیکربندی اپلیکیشن Celery
│   ├── urls.py                  # مسیریابی اصلی URL
│   └── wsgi.py / asgi.py        # نقاط ورود سرور
│
├── core/                        # اپلیکیشن اصلی Django
│   ├── models.py                # مدل‌های Building و BuildingImage با PostGIS
│   ├── views.py                 # ViewSet‌های API + نمای صفحه دمو
│   ├── serializers.py           # سریالایزرهای DRF با اعتبارسنجی سفارشی
│   ├── tasks.py                 # تسک Celery — خط لوله استنتاج ML
│   ├── urls.py                  # پیکربندی مسیریاب API
│   ├── admin.py                 # سفارشی‌سازی پنل ادمین Django
│   └── templates/core/
│       └── detector.html        # صفحه دمو فرانت‌اند
│
├── predict.py                   # ماژول استنتاج ML (پیش‌بینی یک تصویر)
├── train_model.py               # اسکریپت آموزش مدل ML (ResNet18)
├── augment_dataset.py           # اسکریپت افزایش داده (۱۱ روش مختلف)
│
├── ml_model/
│   └── building_classifier.pth  # چک‌پوینت مدل آموزش‌دیده (۴۳ مگابایت)
│
├── test_dataset/                # تصاویر آموزش و اعتبارسنجی
│   ├── historic_building/       # ۱۰۰ تصویر (۱۱ اصلی + ۸۹ تقویت‌شده)
│   ├── modern_office/           # ۱۰۰ تصویر (۱۰ اصلی + ۹۰ تقویت‌شده)
│   └── residential_tower/       # ۱۰۰ تصویر (۱۰ اصلی + ۹۰ تقویت‌شده)
│
└── media/                       # تصاویر آپلود‌شده توسط کاربران
    └── building_images/
```

---

## 🔌 مستندات API

### ساختمان‌ها (Buildings)
| متد | آدرس | توضیح |
|-----|------|-------|
| `GET` | `/api/buildings/` | لیست همه ساختمان‌ها (به‌همراه تعداد تصاویر و پردازش‌شده‌ها) |
| `POST` | `/api/buildings/` | ایجاد ساختمان جدید |
| `GET` | `/api/buildings/{id}/` | جزئیات یک ساختمان |

### تصاویر ساختمان (Building Images)
| متد | آدرس | توضیح |
|-----|------|-------|
| `POST` | `/api/building-images/` | آپلود تصویر → شروع خودکار پردازش ML |
| `GET` | `/api/building-images/` | لیست همه تصاویر (قابل فیلتر) |
| `GET` | `/api/building-images/{id}/` | جزئیات تصویر + نتیجه ML |
| `GET` | `/api/building-images/{id}/status/` | بررسی سبک وضعیت (برای Polling) |
| `POST` | `/api/building-images/{id}/reprocess/` | اجرای مجدد ML روی تصویر موجود |

### احراز هویت (Authentication)
| متد | آدرس | توضیح |
|-----|------|-------|
| `POST` | `/api/token/` | دریافت توکن‌های JWT (دسترسی + رفرش) |
| `POST` | `/api/token/refresh/` | تازه‌سازی توکن دسترسی منقضی‌شده |
| `POST` | `/api/token/verify/` | بررسی اعتبار توکن |

### پارامترهای فیلتر
```
GET /api/building-images/?status=completed     # فیلتر بر اساس وضعیت
GET /api/building-images/?building=3           # فیلتر بر اساس شناسه ساختمان
GET /api/building-images/?status=failed        # یافتن تسک‌های شکست‌خورده
```

### نمونه پاسخ API
```json
{
    "id": 32,
    "building": 1,
    "title": "test_modern_office",
    "image": "/media/building_images/3-3.jpg",
    "image_url": "http://127.0.0.1:8000/media/building_images/3-3.jpg",
    "uploaded_at": "2026-02-22T01:02:45.491711Z",
    "status": "completed",
    "predicted_class": "modern_office",
    "confidence": 0.9775,
    "result_data": {
        "predicted_class": "modern_office",
        "confidence": 0.9775,
        "processing_time": 6.23,
        "all_probabilities": {
            "historic_building": 0.0021,
            "modern_office": 0.9775,
            "residential_tower": 0.0204
        }
    }
}
```

---

## ⚙️ نصب و راه‌اندازی

### پیش‌نیازها
- Python 3.13 یا بالاتر
- PostgreSQL 16 با افزونه PostGIS 3.6
- Redis 5.0 یا بالاتر

### ۱. کلون و نصب وابستگی‌ها

```bash
git clone https://github.com/alighanami/building-detector.git
cd building-detector

python -m venv .venv
# ویندوز:
.venv\Scripts\activate
# لینوکس/مک:
source .venv/bin/activate

pip install django djangorestframework djangorestframework-simplejwt
pip install django-cors-headers celery redis
pip install torch torchvision pillow psycopg2-binary
```

### ۲. راه‌اندازی پایگاه‌داده

```sql
-- در PostgreSQL (با psql یا pgAdmin):
CREATE DATABASE building_detector;
\c building_detector
CREATE EXTENSION postgis;
```

فایل `backend/settings.py` را با اطلاعات دیتابیس خود به‌روزرسانی کنید:
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.contrib.gis.db.backends.postgis',
        'NAME': 'building_detector',
        'USER': 'postgres',
        'PASSWORD': 'رمز_عبور_شما',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

### ۳. اجرای مایگریشن و ساخت سوپریوزر

```bash
python manage.py migrate
python manage.py createsuperuser
```

### ۴. آموزش مدل ML (اختیاری)

اگر می‌خواهید مدل را از نو آموزش دهید:
```bash
# مرحله ۱: افزایش داده (۳۱ تصویر → ۳۰۰ تصویر)
python augment_dataset.py

# مرحله ۲: آموزش ResNet18 (حدود ۱۰ دقیقه روی CPU)
python train_model.py
```

یا از مدل از پیش آموزش‌دیده‌ای که در پوشه `ml_model/` قرار دارد استفاده کنید.

### ۵. اجرای برنامه

شما به **۳ ترمینال هم‌زمان** نیاز دارید:

```bash
# ترمینال ۱: سرور Redis
redis-server

# ترمینال ۲: ورکر Celery
celery -A backend worker --loglevel=info --pool=solo

# ترمینال ۳: سرور Django
python manage.py runserver
```

### ۶. مشاهده دمو

مرورگر خود را باز کنید:
```
http://127.0.0.1:8000/
```

---

## 🧪 تست

### تست سریع API
```bash
# آپلود یک تصویر
curl -X POST http://127.0.0.1:8000/api/building-images/ \
  -F "image=@test_dataset/modern_office/3-3.jpg" \
  -F "title=test" \
  -F "building=1"

# بررسی نتیجه (بعد از چند ثانیه صبر کنید)
curl http://127.0.0.1:8000/api/building-images/1/status/
```

### تست پیش‌بینی ML
```bash
python predict.py test_dataset/historic_building/2023-06-07.jpg
# خروجی: historic_building (83.4%)

python predict.py test_dataset/modern_office/3-3.jpg
# خروجی: modern_office (97.8%)

python predict.py test_dataset/residential_tower/32_0.jpg
# خروجی: residential_tower (98.4%)
```

---

## 🛠️ فناوری‌های استفاده‌شده

| لایه | فناوری | کاربرد |
|------|--------|--------|
| **زبان برنامه‌نویسی** | Python 3.13 | زبان اصلی پروژه |
| **فریمورک وب** | Django 5.2 | فریمورک بک‌اند |
| **ساخت API** | Django REST Framework | ایجاد API مبتنی بر REST |
| **احراز هویت** | SimpleJWT | احراز هویت مبتنی بر توکن |
| **پایگاه‌داده** | PostgreSQL 16 | ذخیره‌سازی اصلی داده‌ها |
| **داده فضایی** | PostGIS 3.6 + GDAL/GEOS | کوئری‌های جغرافیایی و فیلدهای GIS |
| **صف تسک** | Celery 5.6 | پردازش غیرهمزمان در پس‌زمینه |
| **بروکر پیام** | Redis 5.0 | صف پیام و ذخیره نتایج تسک‌ها |
| **فریمورک یادگیری عمیق** | PyTorch 2.10 | استنتاج و آموزش مدل |
| **مدل هوش مصنوعی** | ResNet18 | دسته‌بند با Transfer Learning |
| **پردازش تصویر** | Pillow, torchvision | افزایش داده و تبدیل تصاویر |
| **رابط کاربری** | HTML/CSS/JS | صفحه دمو تعاملی |

---

## 📊 نتایج آموزش مدل

```
دور  ۱ از ۱۰  →  آموزش: ۸۳.۱٪    اعتبارسنجی: ۱۰۰.۰٪
دور  ۵ از ۱۰  →  آموزش: ۹۶.۸٪    اعتبارسنجی: ۱۰۰.۰٪
دور ۱۰ از ۱۰  →  آموزش: ۹۱.۹٪    اعتبارسنجی: ۱۰۰.۰٪

🏆 بهترین دقت اعتبارسنجی: ۱۰۰.۰٪
⏱️  زمان آموزش: ۶۲۱ ثانیه (حدود ۱۰ دقیقه روی CPU)
💾 حجم مدل: ۴۳ مگابایت
```

### خط لوله افزایش داده (Data Augmentation)
| روش | توضیح |
|-----|-------|
| آینه افقی (Horizontal Flip) | تصویر را به‌صورت افقی آینه می‌کند |
| چرخش تصادفی (Rotation ±15°) | چرخش تصادفی در بازه ±۱۵ درجه |
| تغییر روشنایی (Brightness) | تغییر ±۳۰٪ روشنایی تصویر |
| تغییر کنتراست (Contrast) | تغییر ±۳۰٪ کنتراست تصویر |
| برش تصادفی (Random Crop) | برش ۸۵٪ تصادفی + تغییر اندازه به ابعاد اصلی |
| محوسازی گاوسی (Gaussian Blur) | شبیه‌سازی حالت خارج از فوکوس |
| واضح‌سازی (Sharpen) | بهبود و تقویت لبه‌های تصویر |
| ترکیبی (Combined) | اعمال هم‌زمان چند روش افزایش |

**نتیجه: ۳۱ تصویر اصلی → ۳۰۰ تصویر تقویت‌شده** (متعادل بین هر ۳ کلاس)

---

## 🔒 نکات امنیتی

- احراز هویت JWT با چرخش خودکار و لیست‌سیاه توکن‌های منقضی
- محافظت CSRF روی تمام فرم‌ها
- اعتبارسنجی ورودی (حجم فایل، فرمت تصویر، فرمت کد ساختمان)
- دسترسی `AllowAny` فقط برای حالت دمو — در محیط تولید (Production) حتماً به `IsAuthenticated` تغییر دهید
- مقدار `SECRET_KEY` باید در محیط تولید با متغیر محیطی (Environment Variable) جایگزین شود
- مقدار `DEBUG = False` در محیط تولید الزامی است

---

## 📝 تصمیمات طراحی کلیدی

| تصمیم | چرا این انتخاب؟ |
|-------|-----------------|
| **Celery برای پردازش ML** | استنتاج ML حدود ۶ ثانیه طول می‌کشد — نمی‌توان درخواست API را بلاک کرد |
| **بارگذاری تنبل مدل (Lazy Loading)** | مدل PyTorch فقط یک‌بار در هر Worker لود می‌شود، نه در هر تسک جداگانه |
| **استفاده از PostGIS** | آماده‌سازی زیرساخت برای کوئری‌های فضایی در آینده (جستجوی موقعیت ساختمان روی نقشه) |
| **Polling به‌جای WebSocket** | ساده‌تر و کافی برای این مورد استفاده |
| **Endpoint جداگانه وضعیت** | پاسخ سبک‌تر و سریع‌تر برای بررسی مکرر وضعیت |
| **استفاده از `update_fields`** | جلوگیری از Race Condition — فقط فیلدهای تغییریافته به‌روز می‌شوند |
| **Endpoint پردازش مجدد** | امکان اجرای دوباره ML بعد از به‌روزرسانی مدل |
| **فرانت‌اند با Django Template** | پروژه بک‌اند‌محور است — نیازی به فریمورک فرانت‌اند مثل React/Vue نیست |

---

## 🚧 بهبودهای آینده

- [ ] اتصال WebSocket (Django Channels) برای به‌روزرسانی لحظه‌ای وضعیت بدون Polling
- [ ] تشخیص اشیاء (Object Detection) با YOLO به‌جای دسته‌بندی ساده
- [ ] Docker Compose برای راه‌اندازی کل سیستم با یک دستور
- [ ] خط لوله CI/CD با GitHub Actions
- [ ] مستندسازی خودکار API با Swagger/OpenAPI (drf-spectacular)
- [ ] محدودسازی نرخ درخواست (Rate Limiting & Throttling)
- [ ] پشتیبانی از آپلود دسته‌ای چند تصویر
- [ ] نسخه‌بندی مدل ML و امکان تست A/B
- [ ] استقرار روی Kubernetes با پشتیبانی GPU
- [ ] فرانت‌اند حرفه‌ای با React/Next.js

---

## 👤 توسعه‌دهنده

این پروژه به‌عنوان **نمونه‌کار (Portfolio)** ساخته شده و مهارت‌های مهندسی بک‌اند را از طراحی پایگاه‌داده تا استقرار مدل یادگیری ماشین نشان می‌دهد.

---

## 📄 مجوز

این پروژه متن‌باز بوده و تحت [مجوز MIT](LICENSE) در دسترس است.
