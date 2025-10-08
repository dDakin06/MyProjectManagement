# projects_tool/admin.py
from django.contrib import admin
from import_export import resources, fields
from import_export.widgets import ForeignKeyWidget
from import_export.admin import ImportExportModelAdmin
from .models import Project, Board, List, Task, Label

# ---- Resources ----
class ProjectResource(resources.ModelResource):
    class Meta:
        model = Project
        fields = ("id", "title", "description", "image", "slug")

class BoardResource(resources.ModelResource):
    # CSV column "project__title" -> FK Project by title
    project = fields.Field(
        column_name="project__title",
        attribute="project",
        widget=ForeignKeyWidget(Project, "title"),
    )
    class Meta:
        model = Board
        fields = ("id", "project", "title")
        export_order = ("id", "project", "title")

class ListResource(resources.ModelResource):
    # CSV column "board__title" -> FK Board by title
    board = fields.Field(
        column_name="board__title",
        attribute="board",
        widget=ForeignKeyWidget(Board, "title"),
    )
    class Meta:
        model = List
        fields = ("id", "board", "title", "position")
        export_order = ("id", "board", "title", "position")

class TaskResource(resources.ModelResource):
    # Map list by title from the CSV/XLSX column "list__title"
    list = fields.Field(
        column_name="list__title",
        attribute="list",
        widget=ForeignKeyWidget(List, "title"),
    )

    class Meta:
        model = Task
        # IMPORTANT: the PK is task_no, not id
        import_id_fields = ("task_no",)          # <— this fixes the "'id'" error
        fields = (
            "task_no", "list", "title", "description", "priority", "story_points"
        )
        export_order = (
            "task_no", "list", "title", "description", "priority", "story_points"
        )
        skip_unchanged = True
        report_skipped = True

class LabelResource(resources.ModelResource):
    # CSV column "project__title" -> FK Project by title
    project = fields.Field(
        column_name="project__title",
        attribute="project",
        widget=ForeignKeyWidget(Project, "title"),
    )
    class Meta:
        model = Label
        fields = ("id", "project", "title", "colour")
        export_order = ("id", "project", "title", "colour")

# ---- Admin registrations ----
@admin.register(Project)
class ProjectAdmin(ImportExportModelAdmin):
    resource_class = ProjectResource
    list_display = ("title", "description")

@admin.register(Board)
class BoardAdmin(ImportExportModelAdmin):
    resource_class = BoardResource
    list_display = ("title", "project")

@admin.register(List)
class ListAdmin(ImportExportModelAdmin):
    resource_class = ListResource
    list_display = ("title", "board", "position")

@admin.register(Task)
class TaskAdmin(ImportExportModelAdmin):
    resource_class = TaskResource
    list_display = ("title", "list", "priority", "story_points")

@admin.register(Label)
class LabelAdmin(ImportExportModelAdmin):
    resource_class = LabelResource
    list_display = ("title", "project", "colour")
