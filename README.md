# To-Do List Project

A simple Django-based To-Do List application with a web interface and API endpoints.

## What You Get

- Web interface to manage tasks
- REST API to create, read, update, and delete tasks
- SQLite database
- Tests with pytest

## Requirements

- Python 3.8 or higher
- pip

## Getting Started

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Installation

1. **Clone or download the project**
   ```bash
   cd Project-Djangio
   ```

2. **Create a virtual environment** (recommended)
   ```bash
   # On Windows
   python -m venv venv
   venv\Scripts\activate

   # On macOS/Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Initialize the database**
   ```bash
   python manage.py migrate
   ```
   
   Note: The database tables are created automatically using raw SQL when the app starts.

5. **Run the development server**
   ```bash
   python manage.py runserver
   ```

6. **Access the application**
   - Web Interface: http://localhost:8000/
   - API Endpoints: http://localhost:8000/api/tasks/

## Usage

### Web Interface

1. **View Tasks**: Navigate to http://localhost:8000/ to see all tasks
2. **Add Task**: Click "Add Task" or go to http://localhost:8000/add/
3. **Update Task**: Click "Update" button on any task card
4. **Delete Task**: Click "Delete" button on any task card

### API Endpoints

#### Create a Task
```bash
curl -X POST http://localhost:8000/api/tasks/create/ \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Complete project",
    "description": "Finish the To-Do List project",
    "due_date": "2024-12-31",
    "status": "pending"
  }'
```

#### Get All Tasks
```bash
curl -X GET http://localhost:8000/api/tasks/
```

#### Get Task by ID
```bash
curl -X GET http://localhost:8000/api/tasks/1/
```

#### Update Task
```bash
curl -X PUT http://localhost:8000/api/tasks/1/update/ \
  -H "Content-Type: application/json" \
  -d '{
    "status": "completed"
  }'
```

#### Delete Task
```bash
curl -X DELETE http://localhost:8000/api/tasks/1/delete/
```

For detailed API documentation, see [API_DOCUMENTATION.md](API_DOCUMENTATION.md)

## Running Tests

Run all tests:
```bash
pytest
```

Run tests with verbose output:
```bash
pytest -v
```

Run specific test class:
```bash
pytest tests.py::TestCreateTaskAPI
```

Run tests with coverage:
```bash
pytest --cov=tasks
```

## Database Schema

The application uses a single `tasks` table:

```sql
CREATE TABLE tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT,
    due_date TEXT,
    status TEXT DEFAULT 'pending',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
)
```

## Key Implementation Details

### Raw SQL Queries (No ORM)

All database operations use raw SQL queries via `sqlite3` module:

```python
cursor.execute('''
    INSERT INTO tasks (title, description, due_date, status, created_at, updated_at)
    VALUES (?, ?, ?, ?, ?, ?)
''', (title, description, due_date, status, datetime.now().isoformat(), datetime.now().isoformat()))
```

### No Generic Viewsets

All views are implemented as function-based views without using Django REST Framework's generic viewsets:

```python
@csrf_exempt
@require_http_methods(["POST"])
def create_task_api(request):
    # Custom implementation
    ...
```

### Logging

Comprehensive logging is implemented throughout:

```python
logger.info(f"Task created successfully with ID: {task_id}")
logger.error(f"Error creating task: {str(e)}")
```

Logs are written to `todo_app.log` in the project root.

### Exception Handling

All operations include try-except blocks:

```python
try:
    task_id = db_manager.create_task(title, description, due_date, status)
    logger.info(f"Task created successfully via API: ID {task_id}")
    return JsonResponse({'success': True, 'task': task})
except Exception as e:
    logger.error(f"Error creating task via API: {str(e)}")
    return JsonResponse({'success': False, 'error': str(e)}, status=500)
```

## Documentation

- **API Documentation**: See [API_DOCUMENTATION.md](API_DOCUMENTATION.md) for complete API reference
- **Interview Guide**: See [INTERVIEW_GUIDE.md](INTERVIEW_GUIDE.md) for interview preparation

## Project Requirements

- Django application with API endpoints for CRUD operations
- SQLite database with tasks table
- Raw SQL queries (no ORM)
- No generic viewsets
- RESTful API design
- JSON request/response format
- HTML templates for web interface
- Integration of templates with APIs
- Comprehensive logging
- Exception handling
- Testing with pytest
- API documentation
- README with setup instructions

## Troubleshooting

### Database Issues

If you encounter database errors:
```bash
# Delete the database and recreate
rm db.sqlite3
python manage.py runserver
```

### Port Already in Use

If port 8000 is already in use:
```bash
python manage.py runserver 8080
```

### Import Errors

Make sure you've activated your virtual environment and installed all dependencies:
```bash
pip install -r requirements.txt
```

## Development Workflow

1. Make changes to code
2. Run tests: `pytest`
3. Check logs: `tail -f todo_app.log`
4. Test APIs using curl or Postman
5. Test web interface in browser

## Logging Details

Logs include:
- Database connection status
- Task CRUD operations
- API requests and responses
- Errors and exceptions
- Timestamps for all operations

View logs:
```bash
# Windows
type todo_app.log

# macOS/Linux
cat todo_app.log
tail -f todo_app.log  # Follow logs in real-time
```

## Deployment Considerations

For production deployment:

1. Change `DEBUG = False` in settings.py
2. Set a secure `SECRET_KEY`
3. Configure `ALLOWED_HOSTS`
4. Use a production database (PostgreSQL, MySQL)
5. Set up proper authentication
6. Enable HTTPS
7. Configure static file serving
8. Set up proper logging handlers

## Support

For questions or issues:
1. Check the documentation files
2. Review the test cases for usage examples
3. Check the logs for error details

## Author

Created as part of a technical assignment demonstrating Django development skills, API design, database management, and software engineering best practices.


**Note**: This project demonstrates proficiency in:
- Django web development
- RESTful API design
- Raw SQL database operations
- Software testing
- Logging and error handling
- Clean code practices
- Documentation writing
