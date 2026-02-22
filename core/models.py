from operator import index

from django.db import models
from django.contrib.gis.db import models as gis_models


class Building(models.Model):
    """
    Model برای مدیریت ساختمان‌ها
    هر ساختمان می‌تواند چندین تصویر ماهواره‌ای داشته باشد
    """
    name = models.CharField(
        max_length=200,
        help_text="نام ساختمان (مثال: ساختمان مرکزی)"
    )

    building_code = models.CharField(
        max_length=50,
        unique=True,
        help_text="کد یکتای ساختمان (مثال: B001)"
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="تاریخ ثبت ساختمان"
    )

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'ساختمان'
        verbose_name_plural = 'ساختمان‌ها'

    def __str__(self):
        return f"{self.name} ({self.building_code})"


class BuildingImage(models.Model):
    """
    این Model برای ذخیره تصاویر ساختمان‌ها است

    چرا این فیلدها؟
    - title: عنوان تصویر (برای نمایش به کاربر)
    - image: فایل تصویر (آپلود شده توسط کاربر)
    - uploaded_at: زمان آپلود (برای مرتب‌سازی)
    - status: وضعیت پردازش (pending, processing, completed, failed)
    - result_data: نتیجه پردازش ML (در قالب JSON)
    """
    # اتصال اصلی — هر تصویر به یک ساختمان تعلق دارد
    building = models.ForeignKey(
        Building,  # به کدام Model وصل می‌شویم
        on_delete=models.CASCADE,  # اگر Building حذف شد، تصاویرش هم حذف شوند
        related_name='images',  # از طرف Building، با این نام دسترسی داریم
        null=True,  # موقتاً null می‌گذاریم — برای دیتای قدیمی
        blank=True
    )

    title = models.CharField(
        max_length=200,
        help_text="عنوان توصیفی برای تصویر"
    )

    image = models.ImageField(
        upload_to='building_images/',  # پوشه ذخیره: media/building_images/
        help_text="تصویر ماهواره‌ای ساختمان"
    )

    uploaded_at = models.DateTimeField(
        auto_now_add=True,  # زمان ساخت را خودکار ذخیره می‌کند
        help_text="زمان آپلود تصویر"
    )

    # وضعیت پردازش
    STATUS_CHOICES = [
        ('pending', 'در انتظار'),
        ('processing', 'در حال پردازش'),
        ('completed', 'تکمیل شده'),
        ('failed', 'خطا'),
    ]

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,  # فقط این مقادیر مجاز هستند
        default='pending',
        help_text="وضعیت فعلی پردازش"
    )

    # نتیجه ML (JSON) — متادیتا: confidence، class، تعداد ساختمان و...
    result_data = models.JSONField(
        null=True,
        blank=True,
        help_text="نتایج پردازش ML (مثال: confidence، class، تعداد)"
    )

    # هندسه ساختمان‌های شناسایی‌شده — برای query فضایی با PostGIS
    detected_geometry = gis_models.MultiPolygonField(
        srid=4326,  # سیستم مختصات WGS84 (lat/lng)
        null=True,
        blank=True,
        help_text="هندسه ساختمان‌های شناسایی‌شده توسط ML"
    )

    class Meta:
        indexes = [
            models.Index(fields=['status'], name='idx_image_status'),
            models.Index(fields=['status', '-uploaded_at'], name='idx_image_status_date'),
            models.Index(fields=['building', '-uploaded_at'], name='idx_image_building_date'),
        ]
        ordering = ['-uploaded_at']
        verbose_name = 'تصویر ساختمان'
        verbose_name_plural = 'تصاویر ساختمان‌ها'

    # نمایش در Admin و Shell
    def __str__(self):
        return f"{self.id} -{self.title} - {self.status}"
    


