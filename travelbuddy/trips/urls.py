from rest_framework.routers import DefaultRouter

from .views import TripRequestViewSet, TripViewSet


router = DefaultRouter()
router.register(r'trips', TripViewSet, basename='trip')
router.register(r'trip-requests', TripRequestViewSet, basename='trip-request')

urlpatterns = router.urls

