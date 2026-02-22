"""
Building Classifier — Prediction
=================================
یه تصویر بگیر و نوع ساختمان رو تشخیص بده

خروجی:
  - predicted_class: نوع ساختمان (historic_building / modern_office / residential_tower)
  - confidence: درصد اطمینان (0.0 تا 1.0)
  - all_probabilities: احتمال هر کلاس
"""

import os
import torch
import torch.nn as nn
from torchvision import models, transforms
from PIL import Image

# مسیر مدل ذخیره‌شده
MODEL_PATH = os.path.join(os.path.dirname(__file__), 'ml_model', 'building_classifier.pth')
DEVICE = torch.device('cuda' if torch.cuda.is_available() else 'cpu')


def load_model():
    """
    مدل ذخیره‌شده رو لود کن

    چرا جدا از train؟
    - موقع train یه بار آموزش می‌دیم و ذخیره می‌کنیم
    - موقع predict فقط لود می‌کنیم و استفاده می‌کنیم (سریع‌تر)
    """
    # ① فایل ذخیره‌شده رو بخون
    checkpoint = torch.load(MODEL_PATH, map_location=DEVICE, weights_only=False)
    class_names = checkpoint['class_names']

    # ② مدل رو دوباره بساز (همون ساختار train)
    model = models.resnet18(weights=None)  # بدون وزن‌های ImageNet
    num_features = model.fc.in_features
    model.fc = nn.Sequential(
        nn.Dropout(0.3),
        nn.Linear(num_features, 128),
        nn.ReLU(),
        nn.Linear(128, len(class_names))
    )

    # ③ وزن‌های آموزش‌دیده رو بارگذاری کن
    model.load_state_dict(checkpoint['model_state_dict'])
    model = model.to(DEVICE)
    model.eval()  # حالت ارزیابی (Dropout خاموش)

    return model, class_names


def predict_image(image_path, model=None, class_names=None):
    """
    یه تصویر بگیر و نوع ساختمان رو تشخیص بده

    Args:
        image_path: مسیر فایل تصویر
        model: مدل لود‌شده (اختیاری — اگه نباشه خودش لود می‌کنه)
        class_names: نام کلاس‌ها

    Returns:
        dict: {
            'predicted_class': 'historic_building',
            'confidence': 0.95,
            'all_probabilities': {'historic_building': 0.95, 'modern_office': 0.03, 'residential_tower': 0.02}
        }
    """
    # لود مدل (اگه داده نشده)
    if model is None or class_names is None:
        model, class_names = load_model()

    # پیش‌پردازش تصویر (همون transform مرحله validation)
    transform = transforms.Compose([
        transforms.Resize(256),
        transforms.CenterCrop(224),
        transforms.ToTensor(),
        transforms.Normalize(
            mean=[0.485, 0.456, 0.406],
            std=[0.229, 0.224, 0.225]
        )
    ])

    # تصویر رو باز کن و transform کن
    image = Image.open(image_path).convert('RGB')
    input_tensor = transform(image).unsqueeze(0).to(DEVICE)  # unsqueeze: اضافه کردن بعد batch

    # پیش‌بینی
    with torch.no_grad():  # گرادیان لازم نیست (فقط predict)
        outputs = model(input_tensor)
        probabilities = torch.nn.functional.softmax(outputs, dim=1)[0]  # تبدیل به احتمال
        confidence, predicted_idx = torch.max(probabilities, 0)

    # نتیجه
    predicted_class = class_names[predicted_idx.item()]
    confidence_value = confidence.item()

    all_probs = {
        class_names[i]: round(probabilities[i].item(), 4)
        for i in range(len(class_names))
    }

    return {
        'predicted_class': predicted_class,
        'confidence': round(confidence_value, 4),
        'all_probabilities': all_probs,
    }


# تست مستقیم
if __name__ == '__main__':
    import sys

    if len(sys.argv) < 2:
        # اگه آرگومان ندادی، یه تصویر تستی بزن
        test_images = [
            ('test_dataset/historic_building/image1.jpg', 'historic_building'),
            ('test_dataset/modern_office/image1.jpg', 'modern_office'),
            ('test_dataset/residential_tower/image1.jpg', 'residential_tower'),
        ]

        print("🔍 تست مدل روی نمونه‌ها:\n")
        model, class_names = load_model()

        for img_path, expected in test_images:
            full_path = os.path.join(os.path.dirname(__file__), img_path)
            if os.path.exists(full_path):
                result = predict_image(full_path, model, class_names)
                status = "✅" if result['predicted_class'] == expected else "❌"
                print(f"{status} {img_path}")
                print(f"   پیش‌بینی: {result['predicted_class']} ({result['confidence']*100:.1f}%)")
                print(f"   احتمالات: {result['all_probabilities']}")
                print()
    else:
        # تصویر از آرگومان
        result = predict_image(sys.argv[1])
        print(f"پیش‌بینی: {result['predicted_class']}")
        print(f"اطمینان: {result['confidence']*100:.1f}%")
        print(f"احتمالات: {result['all_probabilities']}")
