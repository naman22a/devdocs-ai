# FastAPI Guide

FastAPI is a Python web framework for building APIs.

## Dependency Injection

FastAPI provides a dependency injection system using the Depends function.

Dependencies can be used to share database connections, authentication logic, and reusable components between API endpoints.

Example:

```python
from fastapi import Depends, FastAPI

app = FastAPI()

def get_database():
    return "database connection"

@app.get("/users")
def get_users(db = Depends(get_database)):
    return {"message": "Users retrieved"}
```

## Request Validation

FastAPI uses Pydantic models to validate incoming request data.

If the incoming request does not match the expected schema, FastAPI automatically returns a validation error.

## Authentication

FastAPI supports OAuth2 and integrates with JWT-based authentication workflows.

You can use dependency injection to protect endpoints and verify authenticated users.
