import csv
import os
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from projects_tool.models import Project, Board, List, Task, Label


class Command(BaseCommand):
    help = "Import sample data (projects, boards, lists, tasks, labels) from CSV files."

    def add_arguments(self, parser):
        parser.add_argument(
            "--dir",
            default=os.path.join(
                settings.BASE_DIR, "projects_tool", "management", "sample_data"
            ),
            help="Directory containing the CSVs (projects.csv, boards.csv, lists.csv, tasks.csv, labels.csv)",
        )

    def _csv_path(self, base_dir, name):
        path = os.path.join(base_dir, name)
        if not os.path.exists(path):
            raise CommandError(f"CSV not found: {path}")
        return path

    @transaction.atomic
    def handle(self, *args, **opts):
        base_dir = opts["dir"]

        # ---- 1) Projects ----
        projects_map = {}  # csv_project_id -> Project instance
        with open(self._csv_path(base_dir, "projects.csv"), newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                csv_id = row["project_id"].strip()
                title = row.get("title", "").strip()
                description = row.get("description", "").strip()
                proj, _ = Project.objects.get_or_create(title=title, defaults={"description": description})
                # If unique constraint is not title, switch to a different identifier as needed.
                # We store the mapping for later foreign keys:
                projects_map[csv_id] = proj

        # ---- 2) Boards ----
        boards_map = {}  # csv_board_id -> Board instance
        with open(self._csv_path(base_dir, "boards.csv"), newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                csv_id = row["board_id"].strip()
                project_fk = row["project_id"].strip()
                title = row.get("title", "").strip()
                proj = projects_map.get(project_fk)
                if proj is None:
                    raise CommandError(f"Board references missing project_id '{project_fk}'")
                board, _ = Board.objects.get_or_create(project=proj, title=title)
                boards_map[csv_id] = board

        # ---- 3) Lists ----
        lists_map = {}  # csv_list_id -> List instance
        with open(self._csv_path(base_dir, "lists.csv"), newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                csv_id = row["list_id"].strip()
                board_fk = row["board_id"].strip()
                title = row.get("title", "").strip()
                position = int(row.get("position", "0") or 0)
                board = boards_map.get(board_fk)
                if board is None:
                    raise CommandError(f"List references missing board_id '{board_fk}'")
                lst, _ = List.objects.get_or_create(board=board, title=title, defaults={"position": position})
                # If you want to always update position:
                lst.position = position
                lst.save(update_fields=["position"])
                lists_map[csv_id] = lst

        # ---- 4) Tasks ----
        with open(self._csv_path(base_dir, "tasks.csv"), newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                list_fk = row["list_id"].strip()
                board_fk = row["board_id"].strip()  # may be redundant if List -> Board is already set
                title = row.get("title", "").strip()
                position = int(row.get("position", "0") or 0)
                lst = lists_map.get(list_fk)
                board = boards_map.get(board_fk)
                if lst is None:
                    raise CommandError(f"Task references missing list_id '{list_fk}'")
                if board is None:
                    raise CommandError(f"Task references missing board_id '{board_fk}'")
                task, _ = Task.objects.get_or_create(
                    list=lst,
                    title=title,
                    defaults={"position": position, "board": board},
                )
                task.position = position
                task.board = board
                task.save(update_fields=["position", "board"])

        # ---- 5) Labels ----
        # ---- 4) Tasks ----
# ---- 4) Tasks ----
with open(self._csv_path(base_dir, "tasks.csv"), newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)

    # Optional: peek at columns if you need to debug
    # print("DEBUG tasks.csv columns:", reader.fieldnames)

    # Helper to coerce ints safely
    def to_int(val, default=0):
        try:
            return int(val)
        except (TypeError, ValueError):
            return default

    # Map common priority labels -> numeric (adjust to your model)
    PRIORITY_MAP = {
        "low": 1, "medium": 2, "med": 2, "high": 3, "urgent": 4,
        "1": 1, "2": 2, "3": 3, "4": 4
    }

    for row in reader:
        list_fk = (row.get("list_id") or "").strip()
        title = (row.get("title") or "").strip()
        description = (row.get("description") or "").strip()
        priority_raw = (row.get("priority") or "").strip().lower()
        story_points_raw = (row.get("story_points") or "").strip()
        task_no_raw = (row.get("task_no") or "").strip()

        lst = lists_map.get(list_fk)
        if lst is None:
            raise CommandError(f"Task references missing list_id '{list_fk}'")

        # Derive board from the list (since tasks.csv has no board_id)
        board = getattr(lst, "board", None)

        # Decide a "position" if your Task model has one:
        # - Prefer task_no if present
        # - Else fall back to count or zero
        position = to_int(task_no_raw, default=0)

        # Normalise priority:
        # If your Task.priority is an IntegerField with choices, map it:
        priority_val = PRIORITY_MAP.get(priority_raw, to_int(priority_raw, default=0))

        # Coerce story points
        sp = to_int(story_points_raw, default=0)

        # Create or update the Task.
        # Adjust the kwargs to match your Task model fields.
        defaults = {}

        # Only set fields that actually exist on your model:
        if hasattr(Task, "position"):
            defaults["position"] = position
        if hasattr(Task, "board") and board is not None:
            defaults["board"] = board
        if hasattr(Task, "description"):
            defaults["description"] = description
