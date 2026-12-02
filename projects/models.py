from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.utils import timezone

class User(AbstractUser):
    ROLE_CHOICES = [('STUDENT', 'Student'), ('FACULTY', 'Faculty')]
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='STUDENT')
    full_name = models.CharField(max_length=150, blank=True)
    email = models.EmailField(unique=True)
    department = models.CharField(max_length=120, blank=True)
    usn = models.CharField(max_length=20, blank=True, unique=True, null=True)

    def save(self, *args, **kwargs):
        if not self.full_name:
            self.full_name = self.get_full_name() or self.username
        if self.usn == '':
            self.usn = None
        super().save(*args, **kwargs)

    @property
    def is_student(self):
        return self.role == 'STUDENT' and not self.is_superuser

    @property
    def is_faculty(self):
        return self.role == 'FACULTY' and not self.is_superuser

    def __str__(self):
        return f'{self.full_name or self.username} ({self.get_role_display()})'

class Project(models.Model):
    STATUS_CHOICES = [('AVAILABLE', 'Available'), ('ASSIGNED', 'Assigned')]
    DOMAIN_CHOICES = [
        ('AI & ML', 'Artificial Intelligence & Machine Learning'),
        ('WEB', 'Web Development'),
        ('IOT', 'Internet of Things'),
        ('DATA', 'Data Science'),
        ('CYBER', 'Cybersecurity'),
        ('CLOUD', 'Cloud Computing'),
        ('BLOCKCHAIN', 'Blockchain'),
        ('CV', 'Computer Vision'),
        ('MOBILE', 'Mobile Applications'),
        ('OTHER', 'Other'),
    ]
    title = models.CharField(max_length=200)
    description = models.TextField()
    objectives = models.TextField(blank=True)
    domain = models.CharField(max_length=30, choices=DOMAIN_CHOICES)
    department = models.CharField(max_length=120)
    semester = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(8)])
    academic_year = models.CharField(max_length=20, default='2026-27')
    submitted_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='submitted_projects')
    technologies = models.ManyToManyField('Technology', blank=True, related_name='projects')
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default='AVAILABLE')
    selected_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                                    related_name='selected_projects',
                                    limit_choices_to={'role': 'FACULTY'})
    selected_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title

class TeamMember(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='team_members')
    name = models.CharField(max_length=120)
    usn = models.CharField(max_length=20)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f'{self.name} ({self.usn})'

class Technology(models.Model):
    name = models.CharField(max_length=100, unique=True, db_index=True)

    class Meta:
        ordering = ['name']
        verbose_name_plural = 'Technologies'

    def __str__(self):
        return self.name

def project_upload_path(instance, filename):
    return f'project-files/{instance.project_id}/{filename}'

class ProjectFile(models.Model):
    CATEGORY_CHOICES = [
        ('REPORT', 'Project Report'),
        ('RESEARCH', 'Research Paper'),
        ('IMAGE', 'Image / Diagram'),
        ('OTHER', 'Other Supporting File'),
    ]
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='files')
    file = models.FileField(upload_to=project_upload_path)
    category = models.CharField(max_length=12, choices=CATEGORY_CHOICES, default='OTHER')
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.file.name.split('/')[-1]
