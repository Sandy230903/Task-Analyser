from django.urls import path
from . import views

urlpatterns = [
    path('tasks/analyze/', views.analyze_tasks_view, name='analyze-tasks'),
    path('tasks/suggest/', views.suggest_tasks_view, name='suggest-tasks'),
]

