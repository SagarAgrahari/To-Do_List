"""
Tests for the To-Do List API endpoints.
This module tests all CRUD operations using pytest.
"""

import pytest
import json
import os
import sys
import django

# Setup Django settings
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'todo_project.settings')
django.setup()

from django.test import Client
from tasks.database import DatabaseManager


@pytest.fixture
def client():
    """Fixture to provide Django test client."""
    return Client()


@pytest.fixture
def db_manager():
    """Fixture to provide database manager instance."""
    return DatabaseManager()


@pytest.fixture(autouse=True)
def setup_database(db_manager):
    """Setup and teardown database for each test."""
    # Initialize database
    db_manager.init_db()
    
    # Clear any existing tasks
    conn = db_manager.get_connection()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM tasks')
    conn.commit()
    conn.close()
    
    yield
    
    # Cleanup after test
    conn = db_manager.get_connection()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM tasks')
    conn.commit()
    conn.close()


class TestCreateTaskAPI:
    """Tests for creating tasks via API."""
    
    def test_create_task_success(self, client):
        """Test successful task creation."""
        task_data = {
            'title': 'Test Task',
            'description': 'This is a test task',
            'due_date': '2024-12-31',
            'status': 'pending'
        }
        
        response = client.post(
            '/api/tasks/create/',
            data=json.dumps(task_data),
            content_type='application/json'
        )
        
        assert response.status_code == 201
        data = json.loads(response.content)
        assert data['success'] is True
        assert data['task']['title'] == 'Test Task'
        assert data['task']['description'] == 'This is a test task'
    
    def test_create_task_without_title(self, client):
        """Test task creation without required title field."""
        task_data = {
            'description': 'This task has no title',
            'due_date': '2024-12-31'
        }
        
        response = client.post(
            '/api/tasks/create/',
            data=json.dumps(task_data),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = json.loads(response.content)
        assert data['success'] is False
        assert 'Title is required' in data['error']
    
    def test_create_task_with_invalid_json(self, client):
        """Test task creation with invalid JSON."""
        response = client.post(
            '/api/tasks/create/',
            data='invalid json',
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = json.loads(response.content)
        assert data['success'] is False


class TestRetrieveTasksAPI:
    """Tests for retrieving tasks via API."""
    
    def test_get_all_tasks_empty(self, client):
        """Test retrieving tasks when database is empty."""
        response = client.get('/api/tasks/')
        
        assert response.status_code == 200
        data = json.loads(response.content)
        assert data['success'] is True
        assert data['count'] == 0
        assert len(data['tasks']) == 0
    
    def test_get_all_tasks_with_data(self, client, db_manager):
        """Test retrieving tasks when database has tasks."""
        # Create test tasks
        db_manager.create_task('Task 1', 'Description 1', '2024-12-31', 'pending')
        db_manager.create_task('Task 2', 'Description 2', '2024-12-30', 'completed')
        
        response = client.get('/api/tasks/')
        
        assert response.status_code == 200
        data = json.loads(response.content)
        assert data['success'] is True
        assert data['count'] == 2
        assert len(data['tasks']) == 2
    
    def test_get_task_by_id_success(self, client, db_manager):
        """Test retrieving a specific task by ID."""
        task_id = db_manager.create_task('Task 1', 'Description 1', '2024-12-31', 'pending')
        
        response = client.get(f'/api/tasks/{task_id}/')
        
        assert response.status_code == 200
        data = json.loads(response.content)
        assert data['success'] is True
        assert data['task']['id'] == task_id
        assert data['task']['title'] == 'Task 1'
    
    def test_get_task_by_id_not_found(self, client):
        """Test retrieving a non-existent task."""
        response = client.get('/api/tasks/999/')
        
        assert response.status_code == 404
        data = json.loads(response.content)
        assert data['success'] is False
        assert 'not found' in data['error'].lower()


class TestUpdateTaskAPI:
    """Tests for updating tasks via API."""
    
    def test_update_task_success(self, client, db_manager):
        """Test successful task update."""
        task_id = db_manager.create_task('Original Task', 'Original Description', '2024-12-31', 'pending')
        
        update_data = {
            'title': 'Updated Task',
            'description': 'Updated Description',
            'due_date': '2025-01-15',
            'status': 'completed'
        }
        
        response = client.put(
            f'/api/tasks/{task_id}/update/',
            data=json.dumps(update_data),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = json.loads(response.content)
        assert data['success'] is True
        assert data['task']['title'] == 'Updated Task'
        assert data['task']['status'] == 'completed'
    
    def test_update_task_partial(self, client, db_manager):
        """Test partial task update."""
        task_id = db_manager.create_task('Original Task', 'Original Description', '2024-12-31', 'pending')
        
        update_data = {
            'status': 'completed'
        }
        
        response = client.put(
            f'/api/tasks/{task_id}/update/',
            data=json.dumps(update_data),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = json.loads(response.content)
        assert data['success'] is True
        assert data['task']['status'] == 'completed'
        assert data['task']['title'] == 'Original Task'  # Should remain unchanged
    
    def test_update_task_not_found(self, client):
        """Test updating a non-existent task."""
        update_data = {
            'title': 'Updated Task'
        }
        
        response = client.put(
            '/api/tasks/999/update/',
            data=json.dumps(update_data),
            content_type='application/json'
        )
        
        assert response.status_code == 404
        data = json.loads(response.content)
        assert data['success'] is False


class TestDeleteTaskAPI:
    """Tests for deleting tasks via API."""
    
    def test_delete_task_success(self, client, db_manager):
        """Test successful task deletion."""
        task_id = db_manager.create_task('Task to Delete', 'Description', '2024-12-31', 'pending')
        
        response = client.delete(f'/api/tasks/{task_id}/delete/')
        
        assert response.status_code == 200
        data = json.loads(response.content)
        assert data['success'] is True
        
        # Verify task is actually deleted
        task = db_manager.get_task_by_id(task_id)
        assert task is None
    
    def test_delete_task_not_found(self, client):
        """Test deleting a non-existent task."""
        response = client.delete('/api/tasks/999/delete/')
        
        assert response.status_code == 404
        data = json.loads(response.content)
        assert data['success'] is False


class TestDatabaseOperations:
    """Tests for direct database operations."""
    
    def test_database_connection(self, db_manager):
        """Test database connection."""
        conn = db_manager.get_connection()
        assert conn is not None
        conn.close()
    
    def test_create_and_retrieve_task(self, db_manager):
        """Test creating and retrieving a task."""
        task_id = db_manager.create_task('Test Task', 'Test Description', '2024-12-31', 'pending')
        task = db_manager.get_task_by_id(task_id)
        
        assert task is not None
        assert task['id'] == task_id
        assert task['title'] == 'Test Task'
        assert task['description'] == 'Test Description'
    
    def test_update_task_direct(self, db_manager):
        """Test updating a task directly."""
        task_id = db_manager.create_task('Original', 'Original Description', '2024-12-31', 'pending')
        
        success = db_manager.update_task(task_id, title='Updated', status='completed')
        assert success is True
        
        task = db_manager.get_task_by_id(task_id)
        assert task['title'] == 'Updated'
        assert task['status'] == 'completed'
    
    def test_delete_task_direct(self, db_manager):
        """Test deleting a task directly."""
        task_id = db_manager.create_task('Task to Delete', 'Description', '2024-12-31', 'pending')
        
        success = db_manager.delete_task(task_id)
        assert success is True
        
        task = db_manager.get_task_by_id(task_id)
        assert task is None


class TestWebInterface:
    """Tests for web interface views."""
    
    def test_index_page_loads(self, client):
        """Test that index page loads successfully."""
        response = client.get('/')
        assert response.status_code == 200
    
    def test_add_task_page_loads(self, client):
        """Test that add task page loads successfully."""
        response = client.get('/add/')
        assert response.status_code == 200
