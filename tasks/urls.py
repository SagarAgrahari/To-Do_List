"""
URL configuration for tasks app.
"""
from django.urls import path
from . import views

app_name = 'tasks'

urlpatterns = [
    # Web interface URLs
    path('', views.index, name='index'),
    path('add/', views.add_task_page, name='add_task'),
    path('edit/<int:task_id>/', views.edit_task_page, name='edit_task'),
    
    # API endpoints
    path('api/tasks/', views.get_tasks_api, name='get_tasks_api'),
    path('api/tasks/create/', views.create_task_api, name='create_task_api'),
    path('api/tasks/<int:task_id>/', views.get_task_api, name='get_task_api'),
    path('api/tasks/<int:task_id>/update/', views.update_task_api, name='update_task_api'),
    path('api/tasks/<int:task_id>/delete/', views.delete_task_api, name='delete_task_api'),
]
