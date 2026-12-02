
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth import get_user_model
from .models import Project, TeamMember, Technology, ProjectFile

User = get_user_model()


@admin.register(User)
class UserAdmin(BaseUserAdmin):

    fieldsets = BaseUserAdmin.fieldsets + (
        ('ProjectXplore role details', {
            'fields': ('role', 'full_name', 'department', 'usn')
        }),
    )

    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('ProjectXplore role details', {
            'fields': ('role', 'full_name', 'email', 'department', 'usn')
        }),
    )

    list_display = (
        'username', 'full_name', 'email',
        'role', 'department', 'is_active'
    )

    list_filter = ('role', 'department', 'is_active')

    search_fields = ('username', 'full_name', 'email', 'usn')


class TeamMemberInline(admin.TabularInline):
    model = TeamMember
    extra = 0


class ProjectFileInline(admin.TabularInline):
    model = ProjectFile
    extra = 0
    readonly_fields = ('uploaded_at',)


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):

    list_display = (
        'title', 'submitted_by', 'department',
        'domain', 'status', 'selected_by', 'created_at'
    )

    list_filter = (
        'status', 'domain', 'department',
        'semester', 'academic_year'
    )

    search_fields = (
        'title', 'description',
        'submitted_by__full_name',
        'submitted_by__usn'
    )

    readonly_fields = ('created_at', 'updated_at', 'selected_at')

    filter_horizontal = ('technologies',)

    inlines = [TeamMemberInline, ProjectFileInline]


@admin.register(Technology)
class TechnologyAdmin(admin.ModelAdmin):
    search_fields = ('name',)
    list_display = ('name',)


admin.site.site_header = 'ProjectXplore Administration'
admin.site.site_title = 'ProjectXplore Admin'
admin.site.index_title = 'Manage accounts and project assignments'
