from django.db.models import Count, Q
from django.shortcuts import render
from rest_framework import status
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet

from core.models import Building, BuildingImage
from core.serializers import (
    BuildingSerializer,
    BuildingImageSerializer,
    BuildingImageStatusSerializer,
)


def detector_page(request):
    """
    صفحه اصلی دمو — فرانت ساده HTML

    چرا Django Template و نه React؟
    - ما Backend Developer هستیم
    - یه صفحه دمو فقط لازمه — نه یه SPA کامل
    - Django Template از CSRF محافظت می‌کنه
    """
    return render(request, 'core/detector.html')


class BuildingViewSet(ModelViewSet):
    """
    API ساختمان‌ها

    چرا annotate؟
    - بدون annotate برای هر ساختمان باید query جداگانه بزنیم (N+1)
    - با annotate، تعداد تصاویر و پردازش‌شده‌ها رو یکجا حساب می‌کنیم
    """
    serializer_class = BuildingSerializer

    def get_queryset(self):
        return Building.objects.annotate(
            image_count=Count('images'),
            processed_count=Count('images', filter=Q(images__status='completed')),
        )


class BuildingImageViewSet(ModelViewSet):
    """
    API تصاویر ساختمان

    ✅ POST /api/building-images/     → آپلود + شروع خودکار پردازش ML
    ✅ GET  /api/building-images/     → لیست همه تصاویر + نتایج
    ✅ GET  /api/building-images/{id}/ → جزئیات یک تصویر
    ✅ GET  /api/building-images/{id}/status/ → فقط وضعیت پردازش (سبک)

    ⚠️ AllowAny فقط برای دمو! در production حتماً JWT بذارید.

    🔑 نکته مهم:  perform_create
    - وقتی کاربر POST می‌زنه، DRF اول validate → بعد perform_create رو صدا می‌زنه
    - ما توی perform_create بعد از ذخیره، Celery task رو شروع می‌کنیم
    - یعنی آپلود + شروع پردازش = یک درخواست!
    """
    queryset = BuildingImage.objects.select_related('building')
    serializer_class = BuildingImageSerializer
    permission_classes = [AllowAny]  # دمو — در production عوض کنید

    def perform_create(self, serializer):
        """
        بعد از ذخیره تصویر → خودکار Celery task شروع بشه

        چرا اینجا و نه توی serializer؟
        - Serializer فقط مسئول validation و تبدیل داده‌هاست
        - شروع task یه side-effect هست ← جاش توی View هست
        - اصل Separation of Concerns (جداسازی مسئولیت‌ها)
        """
        # ① تصویر رو ذخیره کن (Django اول save رو صدا می‌زنه)
        image = serializer.save()

        # ② Celery task رو شروع کن (غیرهمزمان)
        from core.tasks import process_building_image
        task = process_building_image.delay(image.id)
        # delay() = اجرای async توی Worker
        # image.id رو پاس می‌ده چون Worker نمی‌تونه object بگیره

        # ③ task_id رو برای ردیابی ذخیره کن (اختیاری — برای آینده)
        # بعداً می‌تونیم task_id رو توی دیتابیس ذخیره کنیم

    @action(detail=True, methods=['get'], url_path='status')
    def check_status(self, request, pk=None):
        """
        GET /api/building-images/{id}/status/

        چرا endpoint جدا؟
        - کاربر بعد از آپلود، هر چند ثانیه وضعیت رو چک می‌کنه (polling)
        - نباید کل data بیاد — فقط status و نتیجه
        - سریع‌تر و سبک‌تر از GET /api/building-images/{id}/

        مثال پاسخ:
        {
            "id": 5,
            "status": "completed",
            "predicted_class": "modern_office",
            "confidence": 0.978,
            "result_data": { ... }
        }
        """
        image = self.get_object()
        serializer = BuildingImageStatusSerializer(image)
        return Response(serializer.data)

    @action(detail=True, methods=['post'], url_path='reprocess')
    def reprocess(self, request, pk=None):
        """
        POST /api/building-images/{id}/reprocess/

        دوباره پردازش کن — اگه قبلاً failed شده یا می‌خوای مدل جدید تست کنی

        چرا لازمه؟
        - شاید مدل آپدیت شده ← نتیجه جدید می‌خوایم
        - شاید اولین بار خطا خورده ← دوباره امتحان
        """
        image = self.get_object()

        # ریست وضعیت
        image.status = 'pending'
        image.result_data = None
        image.save(update_fields=['status', 'result_data'])

        # دوباره task بفرست
        from core.tasks import process_building_image
        process_building_image.delay(image.id)

        return Response(
            {'message': 'پردازش مجدد شروع شد', 'id': image.id},
            status=status.HTTP_202_ACCEPTED,
        )

    def list(self, request, *args, **kwargs):
        """
        GET /api/building-images/?status=completed&building=3

        فیلتر اختیاری:
        - ?status=pending|processing|completed|failed
        - ?building=3 (فقط تصاویر ساختمان 3)
        """
        queryset = self.get_queryset()

        # فیلتر status
        status_filter = request.query_params.get('status')
        if status_filter:
            queryset = queryset.filter(status=status_filter)

        # فیلتر building
        building_filter = request.query_params.get('building')
        if building_filter:
            queryset = queryset.filter(building_id=building_filter)

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)







