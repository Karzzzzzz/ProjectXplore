from django import forms

class MultipleFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True

class MultipleFileField(forms.FileField):
    def __init__(self, *args, **kwargs):
        kwargs.setdefault('widget', MultipleFileInput(attrs={'multiple': True}))
        super().__init__(*args, **kwargs)

    def clean(self, data, initial=None):
        single_clean = super().clean
        if not data:
            return []
        if isinstance(data, (list, tuple)):
            return [single_clean(item, initial) for item in data]
        return [single_clean(data, initial)]
from django.core.exceptions import ValidationError
from .models import Project, TeamMember, ProjectFile, Technology

ALLOWED_EXTENSIONS = {'.pdf', '.doc', '.docx', '.png', '.jpg', '.jpeg', '.webp'}
MAX_FILE_SIZE = 25 * 1024 * 1024

class ProjectForm(forms.ModelForm):
    technology_names = forms.CharField(
        required=False,
        help_text='Separate technologies with commas, for example Python, Django, PostgreSQL.'
    )
    team_names = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'rows': 3}),
        help_text='One team member per line: Full Name, USN. The submitting student is added automatically.'
    )
    attachments = MultipleFileField(
        required=False,
        help_text='PDF, DOC, DOCX, PNG, JPG or WEBP. Maximum 25 MB per file.'
    )

    class Meta:
        model = Project
        fields = ['title', 'description', 'objectives', 'domain', 'department', 'semester', 'academic_year']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 5}),
            'objectives': forms.Textarea(attrs={'rows': 3}),
            'semester': forms.Select(choices=[(i, f'Semester {i}') for i in range(1, 9)]),
        }

    def clean(self):
        cleaned = super().clean()
        # The browser sends multiple files under the same field name.
        request_files = getattr(self, 'request_files', [])
        for f in request_files:
            ext = '.' + f.name.rsplit('.', 1)[-1].lower() if '.' in f.name else ''
            if ext not in ALLOWED_EXTENSIONS:
                raise ValidationError(f'{f.name}: file type is not allowed.')
            if f.size > MAX_FILE_SIZE:
                raise ValidationError(f'{f.name}: file exceeds the 25 MB limit.')
        return cleaned

class ProjectAttachmentForm(forms.Form):
    files = forms.FileField(required=False)
