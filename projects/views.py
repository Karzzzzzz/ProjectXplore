from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Q
from django.http import HttpResponseForbidden, FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from .forms import ProjectForm, ALLOWED_EXTENSIONS, MAX_FILE_SIZE
from .models import Project, TeamMember, ProjectFile, Technology, User

def role_required(role):
    def decorator(view):
        @login_required
        def wrapped(request, *args, **kwargs):
            if request.user.is_superuser:
                return redirect('/admin/')
            if request.user.role != role:
                return HttpResponseForbidden('You do not have permission to access this page.')
            return view(request, *args, **kwargs)
        return wrapped
    return decorator

@login_required
def dashboard(request):
    if request.user.is_superuser:
        return redirect('/admin/')
    if request.user.role == 'FACULTY':
        return redirect('faculty_dashboard')
    return redirect('student_dashboard')

@role_required('STUDENT')
def student_dashboard(request):
    mine = Project.objects.filter(submitted_by=request.user).select_related('selected_by').prefetch_related('technologies')
    context = {
        'my_projects': mine,
        'total': mine.count(),
        'available': mine.filter(status='AVAILABLE').count(),
        'assigned': mine.filter(status='ASSIGNED').count(),
        'recent_projects': mine[:4],
    }
    return render(request, 'projects/student_dashboard.html', context)

@role_required('FACULTY')
def faculty_dashboard(request):
    projects = Project.objects.select_related('submitted_by', 'selected_by').prefetch_related('technologies')
    context = {
        'total': projects.count(),
        'available': projects.filter(status='AVAILABLE').count(),
        'assigned': projects.filter(status='ASSIGNED').count(),
        'my_selections': projects.filter(selected_by=request.user).count(),
        'recent_projects': projects[:5],
    }
    return render(request, 'projects/faculty_dashboard.html', context)

@role_required('STUDENT')
def project_create(request):
    if request.method == 'POST':
        form = ProjectForm(request.POST)
        form.request_files = request.FILES.getlist('attachments')
        if form.is_valid():
            with transaction.atomic():
                project = form.save(commit=False)
                project.submitted_by = request.user
                project.department = request.user.department or form.cleaned_data['department']
                project.save()

                tech_text = form.cleaned_data.get('technology_names', '')
                for name in {x.strip() for x in tech_text.split(',') if x.strip()}:
                    tech, _ = Technology.objects.get_or_create(name=name)
                    project.technologies.add(tech)

                # Submitter is included as a team member when USN exists.
                if request.user.usn:
                    TeamMember.objects.create(project=project, name=request.user.full_name or request.user.username,
                                               usn=request.user.usn)
                for line in form.cleaned_data.get('team_names', '').splitlines():
                    if ',' in line:
                        name, usn = [part.strip() for part in line.split(',', 1)]
                        if name and usn:
                            TeamMember.objects.create(project=project, name=name, usn=usn.upper())

                for f in request.FILES.getlist('attachments'):
                    ProjectFile.objects.create(project=project, file=f)
            messages.success(request, 'Your project proposal has been submitted successfully.')
            return redirect('student_dashboard')
    else:
        form = ProjectForm(initial={'department': request.user.department, 'academic_year': '2026-27'})
    return render(request, 'projects/project_form.html', {'form': form})

@login_required
def project_list(request):
    if request.user.is_superuser:
        return redirect('/admin/')
    qs = Project.objects.select_related('submitted_by', 'selected_by').prefetch_related('technologies')
    query = request.GET.get('q', '').strip()
    domain = request.GET.get('domain', '')
    dept = request.GET.get('department', '')
    technology = request.GET.get('technology', '')
    status = request.GET.get('status', '')
    if query:
        qs = qs.filter(Q(title__icontains=query) | Q(description__icontains=query) |
                       Q(domain__icontains=query) | Q(department__icontains=query) |
                       Q(technologies__name__icontains=query) | Q(submitted_by__full_name__icontains=query))
    if domain:
        qs = qs.filter(domain=domain)
    if dept:
        qs = qs.filter(department__icontains=dept)
    if technology:
        qs = qs.filter(technologies__name__icontains=technology)
    if status in ['AVAILABLE', 'ASSIGNED']:
        qs = qs.filter(status=status)
    if request.user.role == 'STUDENT':
        # Students can browse the repository but their own submissions remain visible too.
        pass
    return render(request, 'projects/project_list.html', {
        'projects': qs.distinct(),
        'query': query, 'domain_filter': domain, 'department_filter': dept,
        'technology_filter': technology, 'status_filter': status,
        'domain_choices': Project.DOMAIN_CHOICES,
        'technologies': Technology.objects.all(),
    })

@login_required
def project_detail(request, pk):
    project = get_object_or_404(Project.objects.select_related('submitted_by', 'selected_by')
                                .prefetch_related('technologies', 'team_members', 'files'), pk=pk)
    if request.user.role == 'STUDENT' and project.submitted_by_id != request.user.id:
        # Students may discover proposals but not access another student's private attachments.
        pass
    return render(request, 'projects/project_detail.html', {'project': project})

@role_required('FACULTY')
@require_POST
def take_project(request, pk):
    with transaction.atomic():
        project = get_object_or_404(Project.objects.select_for_update(), pk=pk)
        if project.status != 'AVAILABLE' or project.selected_by_id is not None:
            messages.warning(request, 'This project has already been selected by another faculty member.')
            return redirect('project_detail', pk=pk)
        project.status = 'ASSIGNED'
        project.selected_by = request.user
        from django.utils import timezone
        project.selected_at = timezone.now()
        project.save(update_fields=['status', 'selected_by', 'selected_at', 'updated_at'])
    messages.success(request, 'Project successfully assigned to you.')
    return redirect('project_detail', pk=pk)

@role_required('FACULTY')
def my_selections(request):
    projects = Project.objects.filter(selected_by=request.user).select_related('submitted_by').prefetch_related('technologies')
    return render(request, 'projects/my_selections.html', {'projects': projects})

@login_required
def download_file(request, file_id):
    project_file = get_object_or_404(ProjectFile.objects.select_related('project'), pk=file_id)
    project = project_file.project
    allowed = request.user.is_superuser or request.user.role == 'FACULTY' or project.submitted_by_id == request.user.id
    if not allowed:
        return HttpResponseForbidden('You are not authorized to download this file.')
    try:
        response = FileResponse(project_file.file.open('rb'), as_attachment=True,
                                filename=project_file.file.name.split('/')[-1])
        return response
    except (FileNotFoundError, ValueError):
        raise Http404('File not found.')
