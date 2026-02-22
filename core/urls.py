from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'buildings', views.BuildingViewSet, basename='building')
router.register(r'building-images', views.BuildingImageViewSet)

urlpatterns = [
    path('', include(router.urls)),
]

