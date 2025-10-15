from django.urls import path, include
from . import views
from django.contrib import admin
from .views import home, ProjectListView, ProjectDetailView


urlpatterns = [
    path('', views.home, name='home'),
    path('projects/', ProjectListView.as_view(), name='projects-list'), 
    path('projects/<int:pk>/', ProjectDetailView.as_view(), name='projects-detail'),
]
