from django.contrib import admin

from core.models import BuildingImage, Building


class BuildingImageInline(admin.TabularInline):
    model = BuildingImage
    extra = 1
    fields = ["image", "title", "uploaded_at"]
    readonly_fields = ["uploaded_at"]


@admin.register(Building)
class BuildingAdmin(admin.ModelAdmin):
    list_display = ['name', 'building_code', 'created_at']
    search_fields = ['name', 'building_code']
    inlines = [BuildingImageInline]


class BuildingImageAdmin(admin.ModelAdmin):
    list_display = ['title', 'status', 'uploaded_at', 'file_size_display']
    list_filter = ['status', 'uploaded_at', 'building']
    search_fields = ['title', 'building__name']
    ordering = ['-uploaded_at']  # مرتب‌سازی بر اساس جدیدترین
    list_per_page = 20  # 20 رکورد در هر صفحه

    # نمایش سفارشی فیلدها
    def file_size_display(self, obj):
        if obj.image:
            size = obj.image.size / 1024  # به KB
            return f"{size:.2f} KB"
        return "-"

    file_size_display.short_description = 'حجم فایل'


admin.site.register(BuildingImage, BuildingImageAdmin)
