from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.shortcuts import get_object_or_404

from .models import Project, Board, List, Task, Label
from .serializers import (
    ProjectSerializer, BoardSerializer, ListSerializer,
    TaskSerializer, LabelSerializer
)


class ProjectViewSet(viewsets.ModelViewSet):
    queryset = Project.objects.all()
    serializer_class = ProjectSerializer


class BoardViewSet(viewsets.ModelViewSet):
    queryset = Board.objects.all()
    serializer_class = BoardSerializer


class ListViewSet(viewsets.ModelViewSet):
    queryset = List.objects.all()
    serializer_class = ListSerializer

    @action(detail=True, methods=["get", "post"], url_path="tasks")
    def tasks(self, request, pk=None):
        """GET /api/lists/<list_id>/tasks/ or POST /api/lists/<list_id>/tasks/"""
        lst = self.get_object()
        if request.method == "GET":
            serializer = TaskSerializer(lst.tasks.all(), many=True)
            return Response(serializer.data)
        elif request.method == "POST":
            serializer = TaskSerializer(data=request.data)
            if serializer.is_valid():
                serializer.save(list=lst)
                return Response(serializer.data, status=status.HTTP_201_CREATED)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=["get", "patch", "delete"], url_path=r"tasks/(?P<task_id>\d+)")
    def task_detail(self, request, pk=None, task_id=None):
        """GET /api/lists/<list_id>/tasks/<task_id>/ etc."""
        lst = self.get_object()
        task = get_object_or_404(Task, pk=task_id)
        if task.list_id != lst.id:
            return Response({"detail": "Task not found in this list"}, status=404)

        if request.method == "GET":
            return Response(TaskSerializer(task).data)
        elif request.method == "PATCH":
            ser = TaskSerializer(task, data=request.data, partial=True)
            ser.is_valid(raise_exception=True)
            ser.save(list=lst)
            return Response(ser.data)
        elif request.method == "DELETE":
            task.delete()
            return Response(status=204)


class TaskViewSet(viewsets.ModelViewSet):
    queryset = Task.objects.all()
    serializer_class = TaskSerializer


class LabelViewSet(viewsets.ModelViewSet):
    queryset = Label.objects.all()
    serializer_class = LabelSerializer
