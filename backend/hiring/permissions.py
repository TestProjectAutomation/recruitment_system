from rest_framework.permissions import BasePermission
from accounts.models import User

class CanManageJobs(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role in [
            User.Role.ADMIN, User.Role.HR_MANAGER, User.Role.RECRUITER
        ]

class CanViewReports(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role in [
            User.Role.ADMIN, User.Role.HR_MANAGER
        ]

class IsOwnerApplicant(BasePermission):
    def has_object_permission(self, request, view, obj):
        # obj is Application
        return request.user.is_authenticated and obj.user_id == request.user.id
