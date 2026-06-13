# Smart Issue Tracker

## Overview

Smart Issue Tracker is a FastAPI-based backend application for managing issues and tasks. It provides CRUD operations, AI-powered priority suggestions, automated testing, and CI/CD integration while following SOLID principles and clean architecture practices.

---

## Features

* Create, update, delete, and retrieve issues
* Filter issues by status
* AI-powered priority suggestion using OpenAI
* SQLite database persistence
* Repository Pattern implementation
* Dependency Injection
* Custom exception handling
* Automated testing with pytest
* Continuous Integration with GitHub Actions

---

## Architecture

```text
FastAPI Router
       ↓
Issue Service
       ↓
Issue Repository
       ↓
SQLite Database

AI Priority Service
       ↓
OpenAI API
```

---

## Project Structure

```text
smart-issue-tracker/
├── app/
│   ├── models/
│   ├── repositories/
│   ├── services/
│   ├── routers/
│   ├── exceptions.py
│   └── main.py
├── tests/
├── .github/workflows/
├── requirements.txt
└── README.md
```

---

## Installation

```bash
git clone <repository-url>
cd smart-issue-tracker
pip install -r requirements.txt
```

---

## Run Application

```bash
uvicorn app.main:app --reload
```

Open:

```text
http://127.0.0.1:8000/docs
```

---

## Running Tests

```bash
pytest
```

Coverage:

```bash
pytest --cov=app
```

Current Coverage: **72%**

---

## API Endpoints

| Method | Endpoint                      | Description            |
| ------ | ----------------------------- | ---------------------- |
| POST   | /issues                       | Create issue           |
| GET    | /issues                       | List issues            |
| GET    | /issues/{id}                  | Get issue by ID        |
| PATCH  | /issues/{id}                  | Update issue           |
| DELETE | /issues/{id}                  | Delete issue           |
| POST   | /issues/{id}/suggest-priority | AI priority suggestion |

---

## Testing

* 17 automated tests
* Mocked repositories and services
* No real database usage during unit testing
* FastAPI TestClient integration tests

---

## Design Decisions

### Repository Pattern

All database access is isolated in the repository layer.

### Dependency Injection

Services receive dependencies through constructors, improving testability and maintainability.

### Service Layer

Business logic remains independent of FastAPI and SQLite.

### SOLID Principles

* Single Responsibility Principle
* Dependency Inversion Principle
* Separation of Concerns

---

## Future Enhancements

* JWT Authentication
* User Management
* PostgreSQL Support
* Docker Deployment
* Role-Based Access Control
