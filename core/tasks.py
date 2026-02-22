import time
from celery import shared_task


# مدل ML رو یه بار لود کن (نه هر بار تسک اجرا بشه)
# این متغیرهای global توی حافظه Worker می‌مونن
_model = None
_class_names = None


def _get_model():
    """
    Lazy Loading: مدل رو فقط بار اول لود کن

    چرا lazy؟
    - Worker ممکنه هیچوقت تسک ML نگیره ← لود بی‌دلیل نکنه
    - ولی وقتی اولین تسک اومد ← لود کنه و بعدش سریع باشه
    """
    global _model, _class_names
    if _model is None:
        from predict import load_model
        _model, _class_names = load_model()
        print("✅ ML model loaded into Celery worker")
    return _model, _class_names


@shared_task
def process_building_image(image_id):
    """
    Task اصلی پردازش تصویر ساختمان — با ML واقعی!

    جریان کار:
    1. تصویر رو از دیتابیس بخون
    2. وضعیت → processing
    3. مدل ML تصویر رو تحلیل کنه
    4. نتیجه واقعی ذخیره + وضعیت → completed
    5. اگه خطا → وضعیت → failed
    """
    from core.models import BuildingImage
    from django.conf import settings

    # ① تصویر رو پیدا کن
    try:
        image = BuildingImage.objects.get(id=image_id)
    except BuildingImage.DoesNotExist:
        return {'error': f'Image {image_id} not found'}

    # ② وضعیت → processing
    image.status = 'processing'
    image.save(update_fields=['status'])

    try:
        # ③ مسیر فایل تصویر
        image_path = image.image.path  # مسیر فیزیکی فایل روی دیسک

        # ④ پیش‌بینی با ML واقعی!
        start_time = time.time()

        model, class_names = _get_model()
        from predict import predict_image
        prediction = predict_image(image_path, model, class_names)

        processing_time = round(time.time() - start_time, 2)

        # ⑤ نتیجه واقعی
        result = {
            'predicted_class': prediction['predicted_class'],
            'confidence': prediction['confidence'],
            'all_probabilities': prediction['all_probabilities'],
            'processing_time': processing_time,
        }

        # ⑥ ذخیره نتیجه + وضعیت → completed
        image.result_data = result
        image.status = 'completed'
        image.save(update_fields=['status', 'result_data'])

        return {'status': 'success', 'image_id': image_id, 'result': result}

    except Exception as e:
        # ⑦ خطا → وضعیت → failed
        image.status = 'failed'
        image.result_data = {'error': str(e)}
        image.save(update_fields=['status', 'result_data'])

        return {'status': 'failed', 'image_id': image_id, 'error': str(e)}
