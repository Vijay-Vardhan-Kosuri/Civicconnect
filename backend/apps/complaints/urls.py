from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    ComplaintCategoryViewSet,
    ComplaintSubcategoryViewSet,
    ComplaintViewSet,
)

router = DefaultRouter()
router.register("categories", ComplaintCategoryViewSet, basename="complaint-categories")
router.register("subcategories", ComplaintSubcategoryViewSet, basename="complaint-subcategories")
router.register("", ComplaintViewSet, basename="complaints")

urlpatterns = [
    path("", include(router.urls)),
]
