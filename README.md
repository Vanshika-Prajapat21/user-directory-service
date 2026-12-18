# User Directory GraphQL Microservice

A backend microservice developed using **FastAPI, Strawberry GraphQL, SQLAlchemy 2.0 Async, and PostgreSQL**.

This project provides a GraphQL API for managing users, employee profiles, and organizational hierarchy with efficient database queries and role-based access control.

## 1. Project Overview

The User Directory GraphQL Microservice supports:

- Creating and fetching users.
- Fetching a single user by ID.
- Filtering users by department, role, active status, and partial name.
- Pagination using limit and offset.
- Manager and direct reports relationships.
- DataLoader batching to reduce the N+1 database query problem.
- Email masking based on user role and identity.
- Updating the logged-in user's profile.
- Admin-only user deactivation using soft delete.
- Asynchronous database operations using SQLAlchemy.

## 2. Technology Stack

- **Language:** Python
- **Backend Framework:** FastAPI
- **API:** Strawberry GraphQL
- **ORM:** SQLAlchemy 2.0 Async
- **Database:** PostgreSQL
- **Database Driver:** asyncpg
- **Configuration:** Pydantic Settings
- **ASGI Server:** Uvicorn
- **Environment Variables:** python-dotenv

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

## 4. Installation and Setup

### Step 1: Clone the Repository

```bash
git clone https://github.com/Vanshika-Prajapat21/user-directory-service.git
```

Navigate to the project directory:

```bash
cd user-directory-service
```

### Step 2: Create a Virtual Environment

```bash
python -m venv venv
```

Activate the virtual environment on Windows:

```bash
venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

## 5. Environment Configuration

Create a `.env` file in the root directory.

Add your PostgreSQL connection URL:

```env
DATABASE_URL=postgresql+asyncpg://username:password@localhost:5432/user_directory_db
```

Replace `username` and `password` with your PostgreSQL credentials.

**Important:** Never commit your actual `.env` file or database password to GitHub.

## 6. Database Setup

Create a PostgreSQL database named:

```text
user_directory_db
```

Create the database tables:

```bash
python create_tables.py
```

The application uses SQLAlchemy models to define the database structure.

### Users Table

The `users` table contains the following fields:

| Column | Description |
|---|---|
| id | Primary key |
| full_name | User's full name |
| email | Unique and indexed email |
| role | ADMIN, MANAGER, DEVELOPER, VIEWER |
| department | User's department |
| bio | User profile description |
| avatar_url | Profile picture URL |
| is_active | Account active status |
| manager_id | Self-referencing foreign key |
| created_at | User creation timestamp |
| updated_at | Last updated timestamp |

### Insert Sample Data

To insert initial sample records, run:

```bash
python seed.py
```

The seed script creates one manager and three developers if their email addresses do not already exist.

The assignment demonstration also creates four separate demo users through GraphQL `createUser` mutations, as explained below.

## 7. Run the Application

Start the FastAPI development server:

```bash
uvicorn app.main:app --reload
```

Application URL:

```text
http://127.0.0.1:8000/
```

GraphiQL interface:

```text
http://127.0.0.1:8000/graphql
```

Use the GraphiQL interface to execute GraphQL queries and mutations.

## 8. GraphQL Queries and Mutations

### 8.1 Fetch All Users

```graphql
query {
  users {
    id
    fullName
    email
    role
    department
    isActive
  }
}
```

### 8.2 Fetch a Single User

```graphql
query {
  user(id: 1) {
    id
    fullName
    email
    role
    department
  }
}
```

### 8.3 Filter Users by Department

```graphql
query {
  users(filter: { department: "IT" }) {
    id
    fullName
    department
  }
}
```

### 8.4 Filter Users by Role

```graphql
query {
  users(filter: { role: DEVELOPER }) {
    id
    fullName
    role
  }
}
```

### 8.5 Filter Active Users

```graphql
query {
  users(filter: { isActive: true }) {
    id
    fullName
    isActive
  }
}
```

### 8.6 Search Users by Partial Name

```graphql
query {
  users(filter: { fullName: "Amit" }) {
    id
    fullName
  }
}
```

### 8.7 Pagination

```graphql
query {
  users(limit: 2, offset: 0) {
    id
    fullName
  }
}
```

### 8.8 Organizational Hierarchy

Fetch users with their managers and direct reports:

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

### 8.9 Create a User

```graphql
mutation {
  createUser(input: {
    fullName: "Test Developer"
    email: "test@example.com"
    role: DEVELOPER
    department: "IT"
    bio: "Backend Developer"
  }) {
    id
    fullName
    email
    role
    department
  }
}
```

### 8.10 Update My Profile

```graphql
mutation {
  updateMyProfile(bio: "Backend Developer") {
    id
    fullName
    bio
  }
}
```

This mutation updates the profile of the user identified by the `X-User-Id` request header.

### 8.11 Deactivate a User

```graphql
mutation {
  deactivateUser(userId: 5) {
    id
    fullName
    email
    isActive
  }
}
```

Only ADMIN users can deactivate accounts.

The application uses **soft delete**, which means the user record remains in the database while `is_active` becomes `false`.

## 9. Demo Data Creation Through GraphQL

As part of the assignment demonstration, four users were created using the GraphQL `createUser` mutation.

### Demo Users

| User | ID | Role | Manager ID |
|---|---:|---|---:|
| Demo Manager | 10 | MANAGER | NULL |
| Demo Developer 1 | 11 | DEVELOPER | 10 |
| Demo Developer 2 | 12 | DEVELOPER | 10 |
| Demo Developer 3 | 13 | DEVELOPER | 10 |

All three developers report to Demo Manager.

### Verify Manager and Direct Reports

```graphql
query {
  user(id: 10) {
    id
    fullName
    directReports {
      id
      fullName
      role
    }
  }
}
```

This demonstrates the self-referencing relationship between managers and their direct reports.

## 10. Request Headers and Email Masking

The application uses request headers to identify the current user and their role.

Example HTTP Headers:

```json
{
  "X-User-Id": "1",
  "X-User-Role": "ADMIN"
}
```

### Email Masking Rules

- ADMIN users can view all users' email addresses.
- Other users can view their own email address.
- Other users' email addresses are masked as `********`.
- The `updateMyProfile` mutation uses the user ID from the request header.
- Only ADMIN users can deactivate accounts.

**Note:** These headers provide request context for the assignment demonstration. They are not a replacement for production authentication and authorization.

## 11. DataLoader Optimization

The application implements Strawberry DataLoader to optimize manager and direct-report queries.

Without DataLoader, fetching multiple users and their relationships can generate unnecessary database queries. This is known as the **N+1 query problem**.

DataLoader batches multiple requests into fewer database queries.

The application uses two DataLoaders:

- `manager_loader`: Loads managers for multiple users.
- `direct_reports_loader`: Loads direct reports for multiple managers.

SQLAlchemy query logging is enabled using:

```python
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=True
)
```

This helps demonstrate batched SQL queries during GraphQL execution.

## 12. Error Handling

The application handles common errors, including:

- Duplicate email addresses.
- Invalid manager IDs.
- User not found.
- Missing user identity in request headers.
- Unauthorized user deactivation.

Database transactions are rolled back when an integrity error occurs.

## 13. Author

**Vanshika Prajapat**

Python Backend Developer Assignment

**Niograph Technology Consulting LLP**