from rest_framework import permissions

class IsAdminUser(permissions.BasePermission):
    """
    Permission check for admin users
    """
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.is_admin()

class IsOwnerOrAdmin(permissions.BasePermission):
    """
    Permission check for object owners or admins
    """
    def has_object_permission(self, request, view, obj):
        if request.user.is_admin():
            return True
        return obj.created_by == request.user

class IsSubmissionOwnerOrAdmin(permissions.BasePermission):
    """
    Permission check for submission owners or admins
    """
    def has_object_permission(self, request, view, obj):
        if request.user.is_admin():
            return True
        return obj.user == request.user