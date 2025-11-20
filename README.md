# FastAPI Redis Demo Application

A comprehensive demonstration project showcasing Python 3.12, FastAPI, and Redis integration with proper error handling, testing, and documentation.

## 🚀 Features

- **Python 3.12** - Latest Python features and performance improvements
- **FastAPI** - Modern, fast web framework for building APIs
- **Redis** - In-memory data structure store for caching and data persistence
- **Pydantic** - Data validation and serialization
- **Comprehensive Testing** - Full test coverage with pytest
- **Error Handling** - Robust exception management and logging
- **Documentation** - Clear docstrings and API documentation
- **Type Hints** - Full type annotation support
- **Async/Await** - Asynchronous programming patterns

## 📋 Requirements

- Python 3.12+
- Redis server
- pip (Python package manager)

## 🛠️ Installation

### 1. Clone the Repository

```bash
git clone <repository-url>
cd Python-Test
```

### 2. Create Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Start Redis Server

Make sure Redis is running on your system:

```bash
# On Windows (if Redis is installed):
redis-server

# On macOS (using Homebrew):
brew services start redis

# On Linux:
sudo systemctl start redis
```

### 5. Environment Configuration

Create a `.env` file in the project root (optional):

```env
# Application Configuration
APP_NAME=FastAPI Redis Demo
DEBUG=false
HOST=0.0.0.0
PORT=8000

# Redis Configuration
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0
REDIS_PASSWORD=

# Cache Configuration
CACHE_TTL=3600
```

## 🚀 Running the Application

### Development Mode

```bash
# Run with auto-reload
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Production Mode

```bash
# Run with production settings
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

### Using Python Module

```bash
python -m app.main
```

## 📚 API Documentation

Once the application is running, visit:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

## 🧪 Testing

### Run All Tests

```bash
pytest
```

### Run Tests with Coverage

```bash
pytest --cov=app --cov-report=html
```

### Run Specific Test Files

```bash
# Test models
pytest tests/test_models.py

# Test services
pytest tests/test_services.py

# Test API endpoints
pytest tests/test_api.py

# Test database operations
pytest tests/test_database.py
```

### Run Tests with Verbose Output

```bash
pytest -v
```

## 📖 API Endpoints

### Health Check

- **GET** `/health` - Check application and Redis health

### User Management

- **POST** `/users` - Create a new user
- **GET** `/users/{user_id}` - Get user by ID
- **PUT** `/users/{user_id}` - Update user information
- **DELETE** `/users/{user_id}` - Delete user
- **GET** `/users` - List users with pagination

### Root

- **GET** `/` - Application information

## 🔧 Project Structure

```
Python-Test/
├── app/
│   ├── __init__.py          # Package initialization
│   ├── main.py             # FastAPI application
│   ├── config.py           # Configuration management
│   ├── database.py         # Redis connection management
│   ├── models.py           # Pydantic models
│   └── services.py         # Business logic
├── tests/
│   ├── __init__.py         # Test package
│   ├── conftest.py         # Test configuration
│   ├── test_models.py      # Model tests
│   ├── test_services.py    # Service tests
│   ├── test_api.py         # API tests
│   └── test_database.py    # Database tests
├── requirements.txt        # Python dependencies
├── .env                    # Environment variables (optional)
└── README.md              # This file
```

## 🏗️ Architecture

### Application Layers

1. **API Layer** (`main.py`) - FastAPI routes and request handling
2. **Service Layer** (`services.py`) - Business logic and data processing
3. **Data Layer** (`database.py`) - Redis operations and connection management
4. **Model Layer** (`models.py`) - Data validation and serialization
5. **Configuration Layer** (`config.py`) - Application settings

### Key Components

- **RedisManager**: Handles Redis connections, operations, and error handling
- **UserService**: Manages user business logic and data operations
- **Pydantic Models**: Data validation, serialization, and API documentation
- **FastAPI Application**: Web framework with automatic API documentation

## 🛡️ Error Handling

The application includes comprehensive error handling:

- **Redis Errors**: Connection failures, timeouts, and operation errors
- **Validation Errors**: Data validation and business rule violations
- **HTTP Errors**: Proper HTTP status codes and error responses
- **Logging**: Structured logging for debugging and monitoring

## 📊 Data Models

### User Model

```python
{
    "id": "uuid-string",
    "name": "User Name",
    "email": "user@example.com",
    "age": 30,
    "role": "user|admin|moderator",
    "created_at": "2023-01-01T00:00:00",
    "updated_at": "2023-01-01T00:00:00"
}
```

### API Response Format

```python
{
    "success": true,
    "message": "Operation successful",
    "data": { ... },
    "errors": null
}
```

## 🔍 Monitoring and Logging

The application includes:

- **Health Checks**: Monitor application and Redis status
- **Structured Logging**: JSON-formatted logs with timestamps
- **Error Tracking**: Comprehensive error reporting and handling
- **Performance Monitoring**: Request/response timing and metrics

## 🚀 Deployment

### Docker Deployment

```dockerfile
FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Environment Variables

Configure the following environment variables for production:

- `REDIS_HOST` - Redis server hostname
- `REDIS_PORT` - Redis server port
- `REDIS_PASSWORD` - Redis authentication password
- `DEBUG` - Enable/disable debug mode
- `HOST` - Application host
- `PORT` - Application port

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit a pull request

## 📝 License

This project is licensed under the MIT License.

## 🆘 Support

For questions or issues:

1. Check the API documentation at `/docs`
2. Review the test cases for usage examples
3. Check the application logs for error details
4. Ensure Redis is running and accessible

## 🔗 Useful Links

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Redis Documentation](https://redis.io/docs/)
- [Pydantic Documentation](https://pydantic-docs.helpmanual.io/)
- [Python 3.12 Features](https://docs.python.org/3.12/whatsnew/3.12.html)

