from rest_framework.routers import DefaultRouter
from hiring.views import JobViewSet, ApplicationViewSet, InterviewViewSet

router = DefaultRouter()
router.register(r"jobs", JobViewSet, basename="jobs")
router.register(r"applications", ApplicationViewSet, basename="applications")
router.register(r"interviews", InterviewViewSet, basename="interviews")

urlpatterns = router.urls
