from django.shortcuts import render, redirect
from projects_tool.models import Project, Board, Label
from django.views import View
from .forms import ProjectForm
from django.contrib import messages
from django.shortcuts import render, get_object_or_404
# Create your views here.
def home(request):
    return render(request, 'pages/home.html')

class ProjectListView(View):
    template_name = 'pages/projects_list.html'

    def get(self, request, *args, **kwargs):
        projects = Project.objects.all().order_by('id')
        return render(request, self.template_name, {'projects': projects})

    def post(self, request, *args, **kwargs):
        form = ProjectForm(request.POST, request.FILES)
        if form.is_valid():
            project = form.save()
            messages.success(request, "Project created.")
            # PRG pattern: redirect after successful POST
            return redirect('projects-list')  # or to a detail page if you’ve made one
        # If invalid, re-render with errors + existing projects
        projects = Project.objects.all().order_by('id')
        messages.error(request, "Please correct the errors below.")
        return render(request, self.template_name, {"projects": projects, "form": form})
class ProjectDetailView(View):
    template_name = "pages/project_detail.html"

    def get(self, request, pk, *args, **kwargs):
        # 1) Fetch the project or 404
        project = get_object_or_404(Project, pk=pk)

        # 2) (Optional) Child collections if your models have these FKs
        boards = Board.objects.filter(project=project).order_by("title") if 'Board' in globals() else []
        labels = Label.objects.filter(project=project).order_by("title") if 'Label' in globals() else []

        context = {
            "project": project,
            "boards": boards,
            "labels": labels,
        }
        return render(request, self.template_name, context)