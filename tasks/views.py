"""
Views for tasks app.
This module implements API endpoints and web views without using Django ORM or generic viewsets.
"""

import json
import logging
from django.http import JsonResponse, HttpResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from .database import db_manager

logger = logging.getLogger('tasks')


def index(request):
    """Render the main page with task list."""
    try:
        tasks = db_manager.get_all_tasks()
        logger.info(f"Index page loaded with {len(tasks)} tasks")
        return render(request, 'tasks/index.html', {'tasks': tasks})
    except Exception as e:
        logger.error(f"Error loading index page: {str(e)}")
        return render(request, 'tasks/index.html', {'tasks': [], 'error': str(e)})


def add_task_page(request):
    """Render the add task page."""
    logger.info("Add task page loaded")
    return render(request, 'tasks/add_task.html')


def edit_task_page(request, task_id):
    """Render the edit task page with existing task data."""
    try:
        task = db_manager.get_task_by_id(task_id)
        if not task:
            logger.warning(f"Edit page: Task {task_id} not found")
            return render(request, 'tasks/index.html', {
                'tasks': db_manager.get_all_tasks(),
                'error': 'Task not found'
            })
        logger.info(f"Edit task page loaded for task {task_id}")
        return render(request, 'tasks/edit_task.html', {'task': task})
    except Exception as e:
        logger.error(f"Error loading edit page for task {task_id}: {str(e)}")
        return render(request, 'tasks/index.html', {
            'tasks': [],
            'error': str(e)
        })


# API Endpoints

@csrf_exempt
@require_http_methods(["POST"])
def create_task_api(request):
    """
    API endpoint to create a new task.
    
    Expected JSON payload:
    {
        "title": "Task title",
        "description": "Task description",
        "due_date": "2024-12-31",
        "status": "pending"
    }
    """
    try:
        data = json.loads(request.body)
        
        # Validate required fields
        if 'title' not in data or not data['title'].strip():
            logger.warning("Task creation failed: Title is required")
            return JsonResponse({
                'success': False,
                'error': 'Title is required'
            }, status=400)
        
        title = data['title'].strip()
        description = data.get('description', '').strip()
        due_date = data.get('due_date', '')
        status = data.get('status', 'pending')
        
        task_id = db_manager.create_task(title, description, due_date, status)
        
        # Retrieve the created task
        task = db_manager.get_task_by_id(task_id)
        
        logger.info(f"Task created successfully via API: ID {task_id}")
        return JsonResponse({
            'success': True,
            'message': 'Task created successfully',
            'task': task
        }, status=201)
        
    except json.JSONDecodeError as e:
        logger.error(f"Invalid JSON in request: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': 'Invalid JSON format'
        }, status=400)
    except Exception as e:
        logger.error(f"Error creating task via API: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


@require_http_methods(["GET"])
def get_tasks_api(request):
    """
    API endpoint to retrieve all tasks.
    
    Returns JSON array of all tasks.
    """
    try:
        tasks = db_manager.get_all_tasks()
        logger.info(f"Retrieved {len(tasks)} tasks via API")
        return JsonResponse({
            'success': True,
            'count': len(tasks),
            'tasks': tasks
        }, status=200)
    except Exception as e:
        logger.error(f"Error retrieving tasks via API: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


@require_http_methods(["GET"])
def get_task_api(request, task_id):
    """
    API endpoint to retrieve a specific task by ID.
    
    Returns JSON object of the task.
    """
    try:
        task = db_manager.get_task_by_id(task_id)
        if task:
            logger.info(f"Retrieved task {task_id} via API")
            return JsonResponse({
                'success': True,
                'task': task
            }, status=200)
        else:
            logger.warning(f"Task {task_id} not found via API")
            return JsonResponse({
                'success': False,
                'error': 'Task not found'
            }, status=404)
    except Exception as e:
        logger.error(f"Error retrieving task {task_id} via API: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


@csrf_exempt
@require_http_methods(["PUT"])
def update_task_api(request, task_id):
    """
    API endpoint to update a task.
    
    Expected JSON payload:
    {
        "title": "Updated title",
        "description": "Updated description",
        "due_date": "2024-12-31",
        "status": "completed"
    }
    """
    try:
        data = json.loads(request.body)
        
        title = data.get('title')
        description = data.get('description')
        due_date = data.get('due_date')
        status = data.get('status')
        
        # Check if task exists
        existing_task = db_manager.get_task_by_id(task_id)
        if not existing_task:
            logger.warning(f"Update failed: Task {task_id} not found")
            return JsonResponse({
                'success': False,
                'error': 'Task not found'
            }, status=404)
        
        success = db_manager.update_task(task_id, title, description, due_date, status)
        
        if success:
            # Retrieve updated task
            updated_task = db_manager.get_task_by_id(task_id)
            logger.info(f"Task {task_id} updated successfully via API")
            return JsonResponse({
                'success': True,
                'message': 'Task updated successfully',
                'task': updated_task
            }, status=200)
        else:
            logger.error(f"Failed to update task {task_id}")
            return JsonResponse({
                'success': False,
                'error': 'Failed to update task'
            }, status=500)
            
    except json.JSONDecodeError as e:
        logger.error(f"Invalid JSON in update request: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': 'Invalid JSON format'
        }, status=400)
    except Exception as e:
        logger.error(f"Error updating task {task_id} via API: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


@csrf_exempt
@require_http_methods(["DELETE"])
def delete_task_api(request, task_id):
    """
    API endpoint to delete a task.
    """
    try:
        success = db_manager.delete_task(task_id)
        
        if success:
            logger.info(f"Task {task_id} deleted successfully via API")
            return JsonResponse({
                'success': True,
                'message': 'Task deleted successfully'
            }, status=200)
        else:
            logger.warning(f"Delete failed: Task {task_id} not found")
            return JsonResponse({
                'success': False,
                'error': 'Task not found'
            }, status=404)
    except Exception as e:
        logger.error(f"Error deleting task {task_id} via API: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)
