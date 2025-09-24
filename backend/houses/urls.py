from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import HouseViewSet

# Create a router and register the HouseViewSet
router = DefaultRouter()
router.register(r'houses', HouseViewSet, basename='house')

urlpatterns = [
    path('', include(router.urls)),
]