"""
Database module for tasks app.
This module provides raw SQL database operations without using Django ORM.
"""

import sqlite3
import logging
from datetime import datetime
from django.conf import settings

logger = logging.getLogger('tasks')


class DatabaseManager:
    """Manager class for database operations using raw SQL."""
    
    def __init__(self):
        self.db_path = settings.DATABASES['default']['NAME']
    
    def get_connection(self):
        """Get database connection."""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            logger.info("Database connection established successfully")
            return conn
        except sqlite3.Error as e:
            logger.error(f"Database connection error: {str(e)}")
            raise
    
    def init_db(self):
        """Initialize database and create tasks table."""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    description TEXT,
                    due_date TEXT,
                    status TEXT DEFAULT 'pending',
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            conn.commit()
            logger.info("Database initialized successfully")
        except sqlite3.Error as e:
            logger.error(f"Error initializing database: {str(e)}")
            conn.rollback()
            raise
        finally:
            conn.close()
    
    def create_task(self, title, description, due_date, status='pending'):
        """Create a new task."""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO tasks (title, description, due_date, status, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (title, description, due_date, status, datetime.now().isoformat(), datetime.now().isoformat()))
            conn.commit()
            task_id = cursor.lastrowid
            logger.info(f"Task created successfully with ID: {task_id}")
            return task_id
        except sqlite3.Error as e:
            logger.error(f"Error creating task: {str(e)}")
            conn.rollback()
            raise
        finally:
            conn.close()
    
    def get_all_tasks(self):
        """Retrieve all tasks."""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('SELECT * FROM tasks ORDER BY created_at DESC')
            rows = cursor.fetchall()
            tasks = [dict(row) for row in rows]
            logger.info(f"Retrieved {len(tasks)} tasks")
            return tasks
        except sqlite3.Error as e:
            logger.error(f"Error retrieving tasks: {str(e)}")
            raise
        finally:
            conn.close()
    
    def get_task_by_id(self, task_id):
        """Retrieve a task by ID."""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('SELECT * FROM tasks WHERE id = ?', (task_id,))
            row = cursor.fetchone()
            if row:
                task = dict(row)
                logger.info(f"Retrieved task with ID: {task_id}")
                return task
            logger.warning(f"Task with ID {task_id} not found")
            return None
        except sqlite3.Error as e:
            logger.error(f"Error retrieving task: {str(e)}")
            raise
        finally:
            conn.close()
    
    def update_task(self, task_id, title=None, description=None, due_date=None, status=None):
        """Update a task."""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            # Get existing task
            existing_task = self.get_task_by_id(task_id)
            if not existing_task:
                logger.warning(f"Cannot update: Task with ID {task_id} not found")
                return False
            
            # Use existing values if new ones not provided
            title = title if title is not None else existing_task['title']
            description = description if description is not None else existing_task['description']
            due_date = due_date if due_date is not None else existing_task['due_date']
            status = status if status is not None else existing_task['status']
            
            cursor.execute('''
                UPDATE tasks
                SET title = ?, description = ?, due_date = ?, status = ?, updated_at = ?
                WHERE id = ?
            ''', (title, description, due_date, status, datetime.now().isoformat(), task_id))
            conn.commit()
            logger.info(f"Task with ID {task_id} updated successfully")
            return True
        except sqlite3.Error as e:
            logger.error(f"Error updating task: {str(e)}")
            conn.rollback()
            raise
        finally:
            conn.close()
    
    def delete_task(self, task_id):
        """Delete a task."""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('DELETE FROM tasks WHERE id = ?', (task_id,))
            conn.commit()
            deleted = cursor.rowcount > 0
            if deleted:
                logger.info(f"Task with ID {task_id} deleted successfully")
            else:
                logger.warning(f"Task with ID {task_id} not found for deletion")
            return deleted
        except sqlite3.Error as e:
            logger.error(f"Error deleting task: {str(e)}")
            conn.rollback()
            raise
        finally:
            conn.close()


# Initialize database when module is imported
db_manager = DatabaseManager()
