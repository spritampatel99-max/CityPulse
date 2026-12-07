from rest_framework.permissions import SAFE_METHODS, BasePermission

ADMIN_ROLES = {"city_admin", "super_admin"}
STAFF_ROLES = {"moderator", "department_staff", "department_lead", "city_admin", "super_admin"}


class IsAdminRole(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and (user.is_superuser or user.role in ADMIN_ROLES))


class IsStaffRole(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and (user.is_superuser or user.role in STAFF_ROLES))


class IsOwnerOrStaff(BasePermission):
    def has_object_permission(self, request, view, obj):
        user = request.user
        if request.method in SAFE_METHODS:
            return True
        if not user or not user.is_authenticated:
            return False
        if user.is_superuser or user.role in STAFF_ROLES:
            return True
        return getattr(obj, "citizen_id", None) == user.id
