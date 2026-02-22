import os
import sys
import django
from pathlib import Path
import shutil

# مسیر ریشه پروژه
BASE_DIR = Path(__file__).resolve().parent
sys.path.append(str(BASE_DIR))

# تنظیم Django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "backend.settings")
django.setup()

from core.models import Building, BuildingImage


def upload_dataset():
    """آپلود تصاویر از test_dataset به Django"""
    dataset_path = BASE_DIR / "test_dataset"

    # نقشه نام پوشه به نام ساختمان
    building_name_map = {
        "historic_building": "ساختمان تاریخی",
        "modern_office": "ساختمان اداری مدرن",
        "residential_tower": "برج مسکونی",
    }

    total_uploaded = 0

    for folder in dataset_path.iterdir():
        if not folder.is_dir():
            continue

        building_name = building_name_map.get(folder.name)
        if not building_name:
            print(f"⚠️ پوشه ناشناخته: {folder.name}")
            continue

        # ساخت کد یکتا بر اساس نوع
        building_code = folder.name.upper()

        # ساخت یا گرفتن ساختمان (فقط با فیلدهای موجود)
        building, created = Building.objects.get_or_create(
            building_code=building_code,
            defaults={
                "name": building_name,
            },
        )

        if created:
            print(f"✅ ساختمان ساخته شد: {building.name} ({building_code})")
        else:
            print(f"ℹ️ ساختمان موجود: {building.name} ({building_code})")

        # آپلود تصاویر
        for image_path in folder.glob("*"):
            if image_path.suffix.lower() not in [".jpg", ".jpeg", ".png"]:
                continue

            # کپی فایل به media
            dest_dir = BASE_DIR / "media" / "building_images"
            dest_dir.mkdir(parents=True, exist_ok=True)

            dest_file = dest_dir / image_path.name
            shutil.copy(image_path, dest_file)

            # ساخت رکورد BuildingImage
            image_obj, img_created = BuildingImage.objects.get_or_create(
                building=building,
                image=f"building_images/{image_path.name}",
                defaults={
                    "title": f"{building.name} - {image_path.stem}",
                },
            )

            if img_created:
                total_uploaded += 1
                print(f"  📤 {image_path.name}")

    print(f"\n🎉 مجموع تصاویر آپلود شده: {total_uploaded}")


if __name__ == "__main__":
    upload_dataset()
