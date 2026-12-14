# FastAPI Documentation

## Introduction

FastAPI is a Python web framework for building APIs using standard
Python type hints. It is built on Starlette for web functionality
and Pydantic for data validation.

FastAPI automatically generates OpenAPI documentation.

Interactive API documentation is available at:

- /docs: Swagger UI
- /redoc: ReDoc
- /openapi.json: OpenAPI schema

## Routing

Routes are defined using decorators on the FastAPI application.

```python
from fastapi import FastAPI

app = FastAPI()

@app.get("/users/{user_id}")
def get_user(user_id: int):
    return {"user_id": user_id}
```

FastAPI converts path parameters to their declared Python types.
Invalid parameter values result in a 422 validation error.

APIRouter allows developers to organize endpoints into separate modules.
Routers can be registered using app.include_router().

## Request Body and Validation

Pydantic models define the structure of request bodies.

```python
from pydantic import BaseModel, Field

class User(BaseModel):
    name: str
    age: int = Field(ge=18)
```

FastAPI automatically validates incoming request bodies.
A request containing an age below 18 fails validation.

Response models can validate and filter outgoing response data.
They can prevent sensitive fields from being included in API responses.

## Dependency Injection

FastAPI provides dependency injection through the Depends function.

Dependencies can be used for:

- Database connections
- Authentication
- Authorization
- Shared configuration
- Reusable business logic

```python
from fastapi import Depends

def get_database():
    return "database connection"

@app.get("/items")
def get_items(db=Depends(get_database)):
    return {"database": db}
```

Dependencies can depend on other dependencies.
FastAPI normally caches dependency results within a single request.

Dependencies using yield can perform resource cleanup after use.

## Asynchronous Programming

FastAPI supports both synchronous and asynchronous route handlers.

Asynchronous handlers are declared using async def.

```python
@app.get("/health")
async def health():
    return {"status": "healthy"}
```

Asynchronous handlers are useful for non-blocking I/O operations,
such as asynchronous database queries and HTTP requests.

Regular synchronous route handlers are executed in a thread pool.

Blocking operations inside an asynchronous handler can block the
event loop and reduce application concurrency.

## Authentication and Authorization

FastAPI provides security utilities for authentication schemes
including OAuth2 and HTTP Bearer authentication.

JWT access tokens can be used to authenticate API requests.

Authentication verifies the identity of a user.
Authorization determines whether that user has permission to
perform a particular operation.

JWT payloads are not encrypted by default.
Sensitive information should not be stored inside JWT payloads.

## Middleware and CORS

Middleware processes requests before they reach route handlers
and responses before they are returned to clients.

CORSMiddleware controls cross-origin browser requests.

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

An origin consists of a protocol, hostname and port.

CORS is a browser security mechanism and is not a replacement
for authentication or authorization.

## Error Handling

HTTPException is used to return HTTP errors.

```python
from fastapi import HTTPException

@app.get("/documents/{document_id}")
def get_document(document_id: int):
    if document_id != 1:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )
    return {"id": document_id}
```

Common HTTP status codes include:

- 200: Successful request
- 201: Resource created
- 401: Authentication required or invalid credentials
- 403: Access forbidden
- 404: Resource not found
- 422: Request validation failed
- 429: Too many requests
- 500: Internal server error

## Background Tasks

BackgroundTasks allows operations to execute after a response
has been sent to the client.

Background tasks are suitable for lightweight operations such
as sending notifications or writing logs.

They do not provide durable job queues or guaranteed retries.

Long-running or resource-intensive workloads should generally
be delegated to an external worker and task queue.

## Testing

FastAPI provides TestClient for testing HTTP endpoints.

```python
from fastapi.testclient import TestClient

client = TestClient(app)

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}
```

Dependencies can be replaced during testing using
app.dependency_overrides.

## Deployment

FastAPI applications require an ASGI server such as Uvicorn.

```bash
uvicorn main:app --host 0.0.0.0 --port 5000
```

The --reload option is intended for development.

Production deployments should consider HTTPS, health checks,
structured logging, resource limits and graceful shutdown.
