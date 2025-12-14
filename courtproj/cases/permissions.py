from rest_framework import permissions

class IsJudge(permissions.BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.role == 'judge')

class IsJuror(permissions.BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.role == 'juror')

class IsSubmitterOrJudge(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.user.role == 'judge':
            return True
        return getattr(obj, 'submitter', None) == request.user
