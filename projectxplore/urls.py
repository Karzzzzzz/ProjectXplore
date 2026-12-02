from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views

admin.site.site_header = 'ProjectXplore Administration'
admin.site.site_title = 'ProjectXplore Admin'
admin.site.index_title = 'Manage students, faculty and projects'

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('accounts/logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('', include('projects.urls')),
]
