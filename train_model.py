"""
Building Classifier — Training Script
======================================
آموزش مدل ResNet18 برای تشخیص نوع ساختمان

کلاس‌ها:
  0: historic_building  (ساختمان تاریخی)
  1: modern_office      (اداری مدرن)
  2: residential_tower  (برج مسکونی)

مراحل:
  1. داده‌ها رو لود کن و به train/val تقسیم کن
  2. ResNet18 از پیش آموزش‌دیده رو بگیر
  3. لایه آخر رو عوض کن (1000 → 3 کلاس)
  4. آموزش بده
  5. مدل رو ذخیره کن
"""

import os
import copy
import time
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader
from torchvision import datasets, models, transforms

# ===== تنظیمات =====
DATASET_DIR = os.path.join(os.path.dirname(__file__), 'test_dataset')
MODEL_SAVE_PATH = os.path.join(os.path.dirname(__file__), 'ml_model', 'building_classifier.pth')
BATCH_SIZE = 16       # چند تصویر در هر بار آموزش
NUM_EPOCHS = 10       # چند دور کل داده رو ببینه
LEARNING_RATE = 0.001 # سرعت یادگیری
DEVICE = torch.device('cuda' if torch.cuda.is_available() else 'cpu')


def get_data_transforms():
    """
    Transform = پیش‌پردازش تصویر قبل از ورود به مدل

    چرا لازمه؟
    - ResNet18 ورودی 224×224 پیکسل می‌خواد (تصاویر ما سایزهای مختلفن)
    - مقادیر پیکسل باید normalize بشن (مدل با اعداد نرمال بهتر کار می‌کنه)
    - توی train اضافه‌تر augment می‌کنیم (برای یادگیری بهتر)
    """
    data_transforms = {
        # Train: تغییرات بیشتر برای یادگیری بهتر
        'train': transforms.Compose([
            transforms.Resize(256),              # سایز رو ببر به 256
            transforms.RandomCrop(224),           # تصادفی 224×224 ببُر
            transforms.RandomHorizontalFlip(),    # 50% شانس آینه افقی
            transforms.ColorJitter(               # تغییر رنگ تصادفی
                brightness=0.2, contrast=0.2
            ),
            transforms.ToTensor(),                # تبدیل به Tensor (فرمت PyTorch)
            transforms.Normalize(                 # نرمال‌سازی (مقادیر استاندارد ImageNet)
                mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225]
            )
        ]),
        # Validation: فقط resize و normalize (بدون تغییر تصادفی)
        'val': transforms.Compose([
            transforms.Resize(256),
            transforms.CenterCrop(224),           # 224×224 از وسط ببُر
            transforms.ToTensor(),
            transforms.Normalize(
                mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225]
            )
        ]),
    }
    return data_transforms


def prepare_data():
    """
    داده‌ها رو لود کن و 80% train / 20% validation تقسیم کن

    چرا تقسیم؟
    - Train: مدل ازش یاد می‌گیره
    - Validation: تست می‌کنیم مدل روی داده‌ای که ندیده چطور کار می‌کنه
    - اگه تقسیم نکنیم، نمی‌فهمیم مدل واقعاً یاد گرفته یا فقط حفظ کرده (overfitting)
    """
    data_transforms = get_data_transforms()

    # ImageFolder: هر پوشه = یک کلاس (نام پوشه = نام کلاس)
    full_dataset = datasets.ImageFolder(DATASET_DIR, data_transforms['train'])

    # نام کلاس‌ها
    class_names = full_dataset.classes
    print(f"📂 کلاس‌ها: {class_names}")
    print(f"📊 تعداد کل تصاویر: {len(full_dataset)}")

    # تقسیم 80/20
    total = len(full_dataset)
    train_size = int(0.8 * total)
    val_size = total - train_size

    train_dataset, val_dataset = torch.utils.data.random_split(
        full_dataset, [train_size, val_size]
    )

    # Validation باید transform متفاوت داشته باشه (بدون augmentation)
    # ولی چون از random_split استفاده کردیم، ساده نگهش می‌داریم

    print(f"   Train: {train_size} تصویر")
    print(f"   Validation: {val_size} تصویر")

    # DataLoader: داده‌ها رو batch-batch می‌ده به مدل
    dataloaders = {
        'train': DataLoader(train_dataset, batch_size=BATCH_SIZE, shuffle=True),
        'val': DataLoader(val_dataset, batch_size=BATCH_SIZE, shuffle=False),
    }

    dataset_sizes = {'train': train_size, 'val': val_size}

    return dataloaders, dataset_sizes, class_names


def create_model(num_classes):
    """
    ResNet18 از پیش آموزش‌دیده بگیر و لایه آخر رو عوض کن

    چرا ResNet18؟
    - سبک و سریع (18 لایه)
    - روی 1.2 میلیون تصویر آموزش دیده
    - برای داده کم عالیه
    """
    # ① مدل از پیش آموزش‌دیده رو بگیر
    model = models.resnet18(weights=models.ResNet18_Weights.DEFAULT)

    # ② لایه‌های قبلی رو freeze کن (یاد نگیرن، فقط لایه آخر یاد بگیره)
    for param in model.parameters():
        param.requires_grad = False  # گرادیان محاسبه نشه = یاد نگیره

    # ③ لایه آخر رو عوض کن
    # لایه آخر ResNet18: fc (fully connected) — 512 ورودی → 1000 کلاس
    # ما عوضش می‌کنیم: 512 ورودی → 3 کلاس (ساختمان‌های ما)
    num_features = model.fc.in_features  # = 512
    model.fc = nn.Sequential(
        nn.Dropout(0.3),              # 30% نورون‌ها رو تصادفی خاموش کن (جلوگیری از overfitting)
        nn.Linear(num_features, 128), # 512 → 128
        nn.ReLU(),                    # فعال‌سازی
        nn.Linear(128, num_classes)   # 128 → 3 (کلاس‌های ما)
    )

    model = model.to(DEVICE)
    return model


def train_model(model, dataloaders, dataset_sizes, num_epochs):
    """
    آموزش مدل

    هر epoch (دور):
      1. Train: مدل تصاویر رو می‌بینه و یاد می‌گیره
      2. Validation: تست می‌کنیم چقدر درست تشخیص می‌ده
    """

    # Loss Function: اندازه‌گیری خطا (هرچی کمتر = بهتر)
    criterion = nn.CrossEntropyLoss()

    # Optimizer: چطور وزن‌ها رو آپدیت کنه (فقط لایه آخر)
    optimizer = optim.Adam(model.fc.parameters(), lr=LEARNING_RATE)

    # بهترین مدل رو نگه‌دار
    best_model_weights = copy.deepcopy(model.state_dict())
    best_acc = 0.0

    print(f"\n🚀 شروع آموزش روی {DEVICE}...")
    print("-" * 50)

    start_time = time.time()

    for epoch in range(num_epochs):
        print(f"\nEpoch {epoch + 1}/{num_epochs}")

        for phase in ['train', 'val']:
            if phase == 'train':
                model.train()   # حالت آموزش
            else:
                model.eval()    # حالت ارزیابی (Dropout خاموش می‌شه)

            running_loss = 0.0    # مجموع خطا
            running_corrects = 0  # تعداد پیش‌بینی‌های درست

            for inputs, labels in dataloaders[phase]:
                inputs = inputs.to(DEVICE)
                labels = labels.to(DEVICE)

                optimizer.zero_grad()  # گرادیان‌های قبلی رو پاک کن

                # Forward pass
                with torch.set_grad_enabled(phase == 'train'):
                    outputs = model(inputs)       # پیش‌بینی مدل
                    _, preds = torch.max(outputs, 1)  # کلاس با بیشترین احتمال
                    loss = criterion(outputs, labels)  # محاسبه خطا

                    # Backward pass (فقط توی train)
                    if phase == 'train':
                        loss.backward()     # محاسبه گرادیان
                        optimizer.step()    # آپدیت وزن‌ها

                running_loss += loss.item() * inputs.size(0)
                running_corrects += torch.sum(preds == labels.data)

            # محاسبه نتایج این epoch
            epoch_loss = running_loss / dataset_sizes[phase]
            epoch_acc = running_corrects.double() / dataset_sizes[phase]

            print(f"  {phase:5s} → Loss: {epoch_loss:.4f}  Acc: {epoch_acc:.4f} ({epoch_acc*100:.1f}%)")

            # اگه بهترین نتیجه validation بود، ذخیره کن
            if phase == 'val' and epoch_acc > best_acc:
                best_acc = epoch_acc
                best_model_weights = copy.deepcopy(model.state_dict())

    elapsed = time.time() - start_time
    print(f"\n{'=' * 50}")
    print(f"⏱️  زمان آموزش: {elapsed:.0f} ثانیه")
    print(f"🏆 بهترین دقت Validation: {best_acc:.4f} ({best_acc*100:.1f}%)")

    # بهترین وزن‌ها رو برگردون
    model.load_state_dict(best_model_weights)
    return model, best_acc


def save_model(model, class_names):
    """ذخیره مدل آموزش‌دیده"""
    os.makedirs(os.path.dirname(MODEL_SAVE_PATH), exist_ok=True)

    # هم مدل هم اسم کلاس‌ها رو ذخیره می‌کنیم
    torch.save({
        'model_state_dict': model.state_dict(),
        'class_names': class_names,
    }, MODEL_SAVE_PATH)

    size_mb = os.path.getsize(MODEL_SAVE_PATH) / (1024 * 1024)
    print(f"\n💾 مدل ذخیره شد: {MODEL_SAVE_PATH}")
    print(f"   حجم: {size_mb:.1f} MB")


def main():
    print("=" * 50)
    print("🏗️  Building Classifier — Training")
    print("=" * 50)
    print(f"   Device: {DEVICE}")

    # ① داده‌ها رو آماده کن
    dataloaders, dataset_sizes, class_names = prepare_data()

    # ② مدل رو بساز
    model = create_model(num_classes=len(class_names))

    # ③ آموزش بده
    model, best_acc = train_model(model, dataloaders, dataset_sizes, NUM_EPOCHS)

    # ④ ذخیره کن
    save_model(model, class_names)

    print("\n✅ آموزش تمام شد!")


if __name__ == '__main__':
    main()
