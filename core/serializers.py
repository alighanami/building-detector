import re

from rest_framework import serializers

from core.models import Building, BuildingImage


class BuildingSerializer(serializers.ModelSerializer):
    """
    Serializer ساختمان — شامل تعداد تصاویر و آمار پردازش

    چرا image_count و processed_count اضافه کردیم؟
    - کاربر API بدون query اضافی بفهمه چند تصویر داره
    - چند تاش پردازش شده (برای نمایش progress)
    """
    image_count = serializers.IntegerField(read_only=True, default=0)
    processed_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Building
        fields = [
            'id', 'name', 'building_code', 'created_at',
            'image_count', 'processed_count',
        ]

    def validate_building_code(self, value):
        """کد باید با B شروع شده و حداقل 3 رقم داشته باشد (مثال: B001)"""
        if not re.match(r'^B\d{3,}$', value):
            raise serializers.ValidationError("کد باید با B شروع شده و حداقل 3 رقم داشته باشد (مثال: B001)")
        return value

    def validate_name(self, value):
        """نام ساختمان باید حداقل 3 کاراکتر باشد"""
        if len(value.strip()) < 3:
            raise serializers.ValidationError("نام ساختمان باید حداقل 3 کاراکتر باشد")
        return value


class BuildingImageSerializer(serializers.ModelSerializer):
    """
    Serializer تصویر ساختمان — ورودی + خروجی

    نکته مهم:
    - status و result_data فقط read_only هستن (کاربر تغییرشون نمی‌ده)
    - image_url مسیر کامل تصویر رو می‌ده
    - predicted_class و confidence خلاصه نتیجه ML هستن
    """
    # فیلدهای محاسباتی (فقط خروجی)
    image_url = serializers.SerializerMethodField()
    predicted_class = serializers.SerializerMethodField()
    confidence = serializers.SerializerMethodField()

    class Meta:
        model = BuildingImage
        fields = [
            'id', 'building', 'title', 'image', 'image_url',
            'uploaded_at', 'status',
            'predicted_class', 'confidence', 'result_data',
        ]
        read_only_fields = ['status', 'result_data']
        # status و result_data رو سیستم پر می‌کنه نه کاربر

    def get_image_url(self, obj):
        """مسیر کامل تصویر (با دامنه سرور)"""
        request = self.context.get('request')
        if obj.image and request:
            return request.build_absolute_uri(obj.image.url)
        return None

    def get_predicted_class(self, obj):
        """خلاصه: نوع ساختمان پیش‌بینی‌شده"""
        if obj.result_data and 'predicted_class' in obj.result_data:
            return obj.result_data['predicted_class']
        return None

    def get_confidence(self, obj):
        """خلاصه: درصد اطمینان"""
        if obj.result_data and 'confidence' in obj.result_data:
            return obj.result_data['confidence']
        return None

    def validate_image(self, value):
        """بررسی حجم و فرمت تصویر"""
        # محدودیت حجم: 10MB
        if value.size > 10 * 1024 * 1024:
            raise serializers.ValidationError("حجم تصویر نباید بیشتر از 10 مگابایت باشد")
        # فرمت مجاز
        allowed = ['image/jpeg', 'image/png', 'image/webp']
        if value.content_type not in allowed:
            raise serializers.ValidationError("فقط فرمت‌های JPG، PNG و WebP مجاز هستند")
        return value


class BuildingImageStatusSerializer(serializers.ModelSerializer):
    """
    Serializer سبک فقط برای چک وضعیت

    چرا جدا؟
    - وقتی فقط وضعیت می‌خوایی، لازم نیست کل data بیاد
    - سریع‌تر و سبک‌تر (برای polling)
    """
    predicted_class = serializers.SerializerMethodField()
    confidence = serializers.SerializerMethodField()

    class Meta:
        model = BuildingImage
        fields = ['id', 'status', 'predicted_class', 'confidence', 'result_data']

    def get_predicted_class(self, obj):
        if obj.result_data and 'predicted_class' in obj.result_data:
            return obj.result_data['predicted_class']
        return None

    def get_confidence(self, obj):
        if obj.result_data and 'confidence' in obj.result_data:
            return obj.result_data['confidence']
        return None



