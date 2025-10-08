from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ProjectViewSet, BoardViewSet, ListViewSet, TaskViewSet, LabelViewSet

router = DefaultRouter()
router.register(r"projects", ProjectViewSet)
router.register(r"boards", BoardViewSet)
router.register(r"lists", ListViewSet)
router.register(r"tasks", TaskViewSet)
router.register(r"labels", LabelViewSet)

urlpatterns = [
    path("", include(router.urls)),
]
