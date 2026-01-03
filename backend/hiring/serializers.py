from rest_framework import serializers
from hiring.models import Job, Application, Interview, InterviewFeedback, ApplicationStageHistory

class JobSerializer(serializers.ModelSerializer):
    class Meta:
        model = Job
        fields = "__all__"
        read_only_fields = ("id","created_by","created_at","updated_at","published_at")

class ApplicationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Application
        fields = "__all__"
        read_only_fields = ("id","user","applied_at","stage_changed_at")

class ApplicationStageHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = ApplicationStageHistory
        fields = "__all__"
        read_only_fields = ("id","created_at","changed_by")

class InterviewSerializer(serializers.ModelSerializer):
    class Meta:
        model = Interview
        fields = "__all__"
        read_only_fields = ("id","created_at","updated_at","feedback_submitted")

class InterviewFeedbackSerializer(serializers.ModelSerializer):
    class Meta:
        model = InterviewFeedback
        fields = "__all__"
        read_only_fields = ("id","interviewer","submitted_at")
