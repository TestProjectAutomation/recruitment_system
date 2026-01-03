from django.shortcuts import render

# Create your views here.
from django.utils import timezone
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response

from accounts.models import User
from hiring.models import Job, Application, Interview, InterviewFeedback, ApplicationStageHistory
from hiring.serializers import (
    JobSerializer, ApplicationSerializer, InterviewSerializer,
    InterviewFeedbackSerializer, ApplicationStageHistorySerializer
)
from hiring.permissions import CanManageJobs, IsOwnerApplicant

class JobViewSet(viewsets.ModelViewSet):
    queryset = Job.objects.all()
    serializer_class = JobSerializer
    filterset_fields = ("status","department","employment_type","experience_level")
    search_fields = ("title","description","department","location")
    ordering_fields = ("created_at","published_at")

    def get_permissions(self):
        if self.action in ("list","retrieve"):
            return [permissions.AllowAny()]
        return [CanManageJobs()]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    @action(detail=True, methods=["post"], permission_classes=[CanManageJobs])
    def publish(self, request, pk=None):
        job = self.get_object()
        job.status = Job.Status.PUBLISHED
        job.published_at = timezone.now()
        job.save(update_fields=["status","published_at","updated_at"])
        return Response({"status":"published"})

    @action(detail=True, methods=["post"], permission_classes=[CanManageJobs])
    def close(self, request, pk=None):
        job = self.get_object()
        job.status = Job.Status.CLOSED
        job.save(update_fields=["status","updated_at"])
        return Response({"status":"closed"})

    @action(detail=True, methods=["get"], permission_classes=[CanManageJobs])
    def applicants(self, request, pk=None):
        job = self.get_object()
        qs = job.applications.select_related("user").all()
        return Response(ApplicationSerializer(qs, many=True).data)

    @action(detail=False, methods=["get"], permission_classes=[CanManageJobs])
    def stats(self, request):
        return Response({
            "total": Job.objects.count(),
            "published": Job.objects.filter(status=Job.Status.PUBLISHED).count(),
            "closed": Job.objects.filter(status=Job.Status.CLOSED).count(),
        })

class ApplicationViewSet(viewsets.ModelViewSet):
    queryset = Application.objects.select_related("user","job").all()
    serializer_class = ApplicationSerializer
    filterset_fields = ("status","job")
    search_fields = ("user__username","user__email","job__title","source")
    ordering_fields = ("applied_at","stage_changed_at")

    def get_permissions(self):
        if self.action in ("create",):
            return [permissions.IsAuthenticated()]
        # HR/Recruiter/Admin يشوفوا الكل، Applicant يشوف طلباته فقط عبر queryset
        return [permissions.IsAuthenticated()]

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.role == User.Role.APPLICANT:
            return qs.filter(user=self.request.user)
        return qs

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=True, methods=["put"], url_path="status")
    def change_status(self, request, pk=None):
        app = self.get_object()
        old = app.status
        new = request.data.get("status")
        if not new:
            return Response({"detail":"status is required"}, status=400)

        app.status = new
        app.save(update_fields=["status","stage_changed_at"])

        ApplicationStageHistory.objects.create(
            application=app,
            from_status=old,
            to_status=new,
            changed_by=request.user if request.user.is_authenticated else None,
            notes=request.data.get("notes")
        )
        return Response({"from": old, "to": new})

    @action(detail=True, methods=["get"], url_path="timeline")
    def timeline(self, request, pk=None):
        app = self.get_object()
        tl = app.timeline.order_by("-created_at")
        return Response(ApplicationStageHistorySerializer(tl, many=True).data)

    @action(detail=False, methods=["post"], url_path="upload-cv")
    def upload_cv(self, request):
        # أبسط نسخة: ترفع ملف على MEDIA وتطلع رابط
        f = request.FILES.get("file")
        if not f:
            return Response({"detail":"file is required"}, status=400)
        from django.core.files.storage import default_storage
        path = default_storage.save(f"cvs/{timezone.now().timestamp()}_{f.name}", f)
        url = request.build_absolute_uri(f"/media/{path}")
        return Response({"resume_url": url})

class InterviewViewSet(viewsets.ModelViewSet):
    queryset = Interview.objects.select_related("application","interviewer").all()
    serializer_class = InterviewSerializer
    filterset_fields = ("status","type","interviewer")
    ordering_fields = ("scheduled_at","created_at")

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if user.role == User.Role.APPLICANT:
            return qs.filter(application__user=user)
        return qs

    @action(detail=False, methods=["get"], url_path="upcoming")
    def upcoming(self, request):
        qs = self.get_queryset().filter(scheduled_at__gte=timezone.now()).order_by("scheduled_at")[:50]
        return Response(InterviewSerializer(qs, many=True).data)

    @action(detail=False, methods=["get"], url_path="calendar")
    def calendar(self, request):
        # نفس upcoming لكن ممكن تعمل grouping بالواجهة
        return self.upcoming(request)

    @action(detail=True, methods=["post","get"], url_path="feedback")
    def feedback(self, request, pk=None):
        interview = self.get_object()
        if request.method == "GET":
            return Response(InterviewFeedbackSerializer(interview.feedbacks.all(), many=True).data)

        # POST
        serializer = InterviewFeedbackSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(interview=interview, interviewer=request.user)
        interview.feedback_submitted = True
        interview.save(update_fields=["feedback_submitted"])
        return Response(serializer.data, status=status.HTTP_201_CREATED)
