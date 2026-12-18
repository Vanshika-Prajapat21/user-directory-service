# User Directory GraphQL Microservice

A backend microservice built using FastAPI, Strawberry GraphQL, SQLAlchemy 2.0 Async, and PostgreSQL.

## 1. Project Overview

This project provides a GraphQL API to manage users and their organizational hierarchy.

It supports:
- Creating and fetching users.
- Filtering users by department, role, active status, and name.
- Pagination using limit and offset.
- Manager and direct reports relationships.
- DataLoader batching to reduce N+1 database queries.
- Email masking based on user role and identity.
- Updating the logged-in user's profile.
- Admin-only user deactivation.

## 2. Technology Stack

- Python
- FastAPI
- Strawberry GraphQL
- SQLAlchemy 2.0 Async
- PostgreSQL
- asyncpg
- Pydantic Settings
- Uvicorn

## 3. Project Structure

```text
user-directory-service/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── config.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── dataloaders.py
│   ├── context.py
│   └── resolvers.py
│
├── .env
├── .gitignore
├── requirements.txt
├── create_tables.py
├── seed.py
└── README.md
```

## 4. Installation

Clone the repository:

```bash
git clone <your-repository-url>
cd user-directory-service
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## 5. Environment Configuration

Create a `.env` file in the root directory.

Add your PostgreSQL connection URL:

```env
DATABASE_URL=postgresql+asyncpg://username:password@localhost:5432/user_directory_db
```

Replace username and password with your PostgreSQL credentials.

Never commit your actual database password to GitHub.

## 6. Database Setup

Create a PostgreSQL database named:

```text
user_directory_db
```

Create database tables:

```bash
python create_tables.py
```

Insert sample data:

```bash
python seed.py
```

The seed script creates one manager and three developers.

## 7. Run the Application

Start the FastAPI server:

```bash
uvicorn app.main:app --reload
```

Open GraphiQL:

http://127.0.0.1:8000/graphql

## 8. GraphQL Features

### Fetch Users

```graphql
query {
  users {
    id
    fullName
    email
    role
    department
  }
}
```

### Filter Users

```graphql
query {
  users(filter: { department: "IT" }) {
    id
    fullName
    department
  }
}
```

### Pagination

```graphql
query {
  users(limit: 2, offset: 0) {
    id
    fullName
  }
}
```

### Organizational Hierarchy

```graphql
query {
  users {
    id
    fullName
    manager {
      id
      fullName
    }
    directReports {
      id
      fullName
    }
  }
}
```

### Create User

```graphql
mutation {
  createUser(input: {
    fullName: "Test Developer"
    email: "test@example.com"
    role: DEVELOPER
    department: "IT"
  }) {
    id
    fullName
    email
  }
}
```

### Update My Profile

```graphql
mutation {
  updateMyProfile(bio: "Backend Developer") {
    id
    fullName
    bio
  }
}
```

### Deactivate User

```graphql
mutation {
  deactivateUser(userId: 5)
}
```

Only ADMIN users can deactivate accounts.

## 9. Request Headers

The API uses request headers for basic identity and role context.

Example:

```json
{
  "X-User-Id": "1",
  "X-User-Role": "ADMIN"
}
```

- ADMIN can view all email addresses.
- Other users can view their own email address.
- Other users' email addresses are masked.
- updateMyProfile uses the user ID from the request header.
- Only ADMIN can deactivate users.

## 10. DataLoader Optimization

DataLoader batches manager and direct-report database queries.

This helps reduce the N+1 query problem when fetching organizational hierarchy.

## 11. Author

**Vanshika Prajapat**

Python Backend Developer Assignment
