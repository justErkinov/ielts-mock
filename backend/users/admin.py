from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, StudentGroup, ExamCode, EntrySettings


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ['username', 'first_name', 'last_name', 'group', 'is_teacher', 'is_staff', 'is_superuser']
    list_filter = ['group', 'is_teacher', 'is_staff', 'is_active']
    search_fields = ['username', 'first_name', 'last_name', 'email']
    fieldsets = UserAdmin.fieldsets + (
        ('Additional info', {'fields': ('phone', 'is_teacher', 'group')}),
    )

    def has_module_permission(self, request):
        # Hide the Users section from teachers entirely — only superusers manage accounts
        if request.user.is_superuser:
            return True
        return False


@admin.register(StudentGroup)
class StudentGroupAdmin(admin.ModelAdmin):
    list_display = ['name', 'is_active', 'students_count']
    list_filter = ['is_active']

    def students_count(self, obj):
        return obj.students.count()


@admin.register(ExamCode)
class ExamCodeAdmin(admin.ModelAdmin):
    list_display = ['code', 'created_by', 'created_at', 'expires_at']


admin.site.register(EntrySettings)
