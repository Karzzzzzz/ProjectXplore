from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from .models import Project

User = get_user_model()

class ProjectAssignmentTests(TestCase):
    def setUp(self):
        self.student = User.objects.create_user(username='student1', password='Testpass123!',
            role='STUDENT', full_name='Test Student', department='ISE', usn='1RV24IS001')
        self.faculty = User.objects.create_user(username='faculty1', password='Testpass123!',
            role='FACULTY', full_name='Test Faculty', department='ISE')
        self.project = Project.objects.create(title='Test project', description='Description',
            domain='AI & ML', department='ISE', semester=4, academic_year='2026-27',
            submitted_by=self.student)

    def test_student_cannot_take_project(self):
        self.client.login(username='student1', password='Testpass123!')
        response = self.client.post(reverse('take_project', args=[self.project.pk]))
        self.assertEqual(response.status_code, 403)

    def test_faculty_can_take_available_project(self):
        self.client.login(username='faculty1', password='Testpass123!')
        response = self.client.post(reverse('take_project', args=[self.project.pk]))
        self.project.refresh_from_db()
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.project.selected_by, self.faculty)
        self.assertEqual(self.project.status, 'ASSIGNED')

    def test_project_cannot_be_taken_twice(self):
        self.client.login(username='faculty1', password='Testpass123!')
        self.client.post(reverse('take_project', args=[self.project.pk]))
        second_faculty = User.objects.create_user(username='faculty2', password='Testpass123!',
            role='FACULTY', full_name='Second Faculty')
        self.client.logout()
        self.client.login(username='faculty2', password='Testpass123!')
        self.client.post(reverse('take_project', args=[self.project.pk]))
        self.project.refresh_from_db()
        self.assertEqual(self.project.selected_by, self.faculty)
