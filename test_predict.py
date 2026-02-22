from predict import load_model, predict_image

model, class_names = load_model()

tests = [
    ('test_dataset/historic_building/2023-06-07.jpg', 'historic_building'),
    ('test_dataset/modern_office/3-3.jpg', 'modern_office'),
    ('test_dataset/residential_tower/32_0.jpg', 'residential_tower'),
]

print("\n🔍 تست مدل روی هر ۳ کلاس:\n")
for path, expected in tests:
    r = predict_image(path, model, class_names)
    ok = "✅" if r['predicted_class'] == expected else "❌"
    print(f"{ok} {expected}")
    print(f"   پیش‌بینی: {r['predicted_class']} ({r['confidence']*100:.1f}%)")
    print(f"   احتمالات: {r['all_probabilities']}\n")
