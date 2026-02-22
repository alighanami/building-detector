"""
Data Augmentation Script
========================
از هر تصویر موجود، 9 نسخه جدید می‌سازه با تغییرات:
- چرخش (rotation)
- آینه افقی (horizontal flip)
- تنظیم روشنایی (brightness)
- تنظیم کنتراست (contrast)
- برش تصادفی (random crop)
- ترکیب تغییرات

هدف: 31 تصویر → ~310 تصویر (100 تا در هر دسته)
"""

import os
import random
from PIL import Image, ImageEnhance, ImageFilter

# مسیر dataset
DATASET_DIR = os.path.join(os.path.dirname(__file__), 'test_dataset')
TARGET_PER_CLASS = 100  # هدف: 100 تصویر در هر دسته


def augment_image(img, method):
    """
    یه تصویر رو با روش مشخص تغییر بده

    چرا این تغییرات؟
    - مدل ML باید یاد بگیره ساختمان رو از هر زاویه/نور بشناسه
    - بدون augmentation، مدل فقط یه زاویه خاص رو یاد می‌گیره (overfitting)
    """
    if method == 'flip_h':
        # آینه افقی — مثل دیدن ساختمان از طرف دیگه خیابون
        return img.transpose(Image.FLIP_LEFT_RIGHT)

    elif method == 'flip_v':
        # آینه عمودی
        return img.transpose(Image.FLIP_TOP_BOTTOM)

    elif method == 'rotate_90':
        return img.rotate(90, expand=True)

    elif method == 'rotate_180':
        return img.rotate(180)

    elif method == 'rotate_small':
        # چرخش کوچک تصادفی (-15 تا +15 درجه) — مثل عکس کج گرفته شده
        angle = random.uniform(-15, 15)
        return img.rotate(angle, expand=False, fillcolor=(128, 128, 128))

    elif method == 'brightness_up':
        # روشن‌تر — مثل عکس در آفتاب
        enhancer = ImageEnhance.Brightness(img)
        return enhancer.enhance(random.uniform(1.2, 1.5))

    elif method == 'brightness_down':
        # تاریک‌تر — مثل عکس در سایه
        enhancer = ImageEnhance.Brightness(img)
        return enhancer.enhance(random.uniform(0.5, 0.8))

    elif method == 'contrast':
        # تغییر کنتراست
        enhancer = ImageEnhance.Contrast(img)
        return enhancer.enhance(random.uniform(0.7, 1.5))

    elif method == 'crop':
        # برش تصادفی 80% مرکزی — مثل زوم کردن
        w, h = img.size
        crop_w, crop_h = int(w * 0.8), int(h * 0.8)
        left = random.randint(0, w - crop_w)
        top = random.randint(0, h - crop_h)
        cropped = img.crop((left, top, left + crop_w, top + crop_h))
        return cropped.resize((w, h))  # برگردون به سایز اصلی

    elif method == 'blur':
        # کمی تار — شبیه‌سازی کیفیت‌های مختلف دوربین
        return img.filter(ImageFilter.GaussianBlur(radius=1))

    elif method == 'sharpen':
        # واضح‌تر
        return img.filter(ImageFilter.SHARPEN)

    return img


# لیست همه روش‌های augmentation
ALL_METHODS = [
    'flip_h', 'flip_v', 'rotate_90', 'rotate_180', 'rotate_small',
    'brightness_up', 'brightness_down', 'contrast', 'crop', 'blur', 'sharpen'
]


def augment_folder(folder_path, target_count):
    """یه پوشه رو augment کن تا به target_count برسه"""

    # لیست تصاویر اصلی
    original_files = [
        f for f in os.listdir(folder_path)
        if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp'))
        and not f.startswith('aug_')  # تصاویر قبلاً augment شده رو نگیر
    ]

    current_count = len(original_files)
    needed = target_count - current_count
    folder_name = os.path.basename(folder_path)

    print(f"\n📂 {folder_name}: {current_count} تصویر اصلی → هدف {target_count}")

    if needed <= 0:
        print(f"   ✅ کافیه! نیازی به augmentation نیست.")
        return

    print(f"   🔄 ساخت {needed} تصویر جدید...")

    created = 0
    while created < needed:
        for original_file in original_files:
            if created >= needed:
                break

            # تصویر اصلی رو باز کن
            img_path = os.path.join(folder_path, original_file)
            try:
                img = Image.open(img_path).convert('RGB')
            except Exception as e:
                print(f"   ⚠️ خطا در باز کردن {original_file}: {e}")
                continue

            # یه روش تصادفی انتخاب کن
            method = random.choice(ALL_METHODS)

            # augment کن
            new_img = augment_image(img, method)

            # ذخیره با اسم جدید
            base_name = os.path.splitext(original_file)[0]
            new_name = f"aug_{base_name}_{method}_{created}.jpg"
            new_path = os.path.join(folder_path, new_name)

            new_img.save(new_path, 'JPEG', quality=90)
            created += 1

    print(f"   ✅ {created} تصویر جدید ساخته شد!")

    # تعداد نهایی
    total = len([f for f in os.listdir(folder_path)
                 if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp'))])
    print(f"   📊 مجموع: {total} تصویر")


def main():
    print("=" * 50)
    print("🖼️  Data Augmentation Script")
    print("=" * 50)

    categories = ['historic_building', 'modern_office', 'residential_tower']

    for category in categories:
        folder_path = os.path.join(DATASET_DIR, category)
        if os.path.exists(folder_path):
            augment_folder(folder_path, TARGET_PER_CLASS)
        else:
            print(f"⚠️ پوشه {category} پیدا نشد!")

    # خلاصه نهایی
    print("\n" + "=" * 50)
    print("📊 خلاصه نهایی:")
    total = 0
    for category in categories:
        folder_path = os.path.join(DATASET_DIR, category)
        count = len([f for f in os.listdir(folder_path)
                     if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp'))])
        print(f"   {category}: {count} تصویر")
        total += count
    print(f"   مجموع: {total} تصویر")
    print("=" * 50)


if __name__ == '__main__':
    main()
