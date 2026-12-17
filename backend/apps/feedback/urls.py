from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import ComplaintReviewViewSet, FeedbackViewSet

router = DefaultRouter()
router.register("reviews", ComplaintReviewViewSet, basename="complaint-reviews")
router.register("", FeedbackViewSet, basename="feedback")

urlpatterns = [
    path("", include(router.urls)),
]
