
# Anatomy Resource API

Anatomy Resource is a RESTful API designed to provide structured educational information about human anatomy and body systems.

The application supports public access to published anatomy entries, user authentication, role-based authorization, content ownership, and secure content management.

## Technology Stack

- Python 3.13
- Flask
- Flask-SQLAlchemy
- SQLAlchemy
- Flask-Migrate
- Alembic
- Flask-JWT-Extended
- SQLite for local development
- PostgreSQL for production configuration
- Werkzeug password hashing
- Git and GitHub

## Features

- User registration and authentication
- Invitation-based Content Editor registration
- JWT authentication and expiration handling
- Role-based authorization
- Anatomy entry CRUD operations
- Resource ownership enforcement
- Published and unpublished anatomy entries
- User-specific anatomy entry listings
- Database relationships and foreign key enforcement
- Automatic creation and update timestamps
- Optional image metadata fields in the database
- Consistent JSON error responses
- Request body and field validation
- Environment-specific application configuration
- Database schema migrations

## Setup

### Prerequisites

- Python 3.13 or later
- Git
- A terminal

### Clone the repository

```bash
git clone https://github.com/jdavisprsvr-tech/anatomy_resource.git
cd anatomy_resource
```

### Create and activate a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Install dependencies

```bash
pip install -r requirements.txt
```

## Environment Variables

The application reads environment variables from a `.env` file located inside the `anatomy_resource/` directory.

Copy the provided example file:

```bash
cp anatomy_resource/.env.example anatomy_resource/.env
```

Replace the placeholder values with your own configuration.

| Variable | Purpose |
|---|---|
| SECRET_KEY | Flask application security and signing |
| JWT_SECRET | Signing and verification of JWT access tokens |
| CONTENT_EDITOR_INVITE_CODE | Invitation code required for Content Editor registration |
| DATABASE_URL | Database connection configuration |

SQLite is used for local development. PostgreSQL is intended for production configuration.

Never commit the real `.env` file or expose passwords, JWTs, invitation codes, or secret keys.

## Database Migrations

This project uses Flask-Migrate and Alembic to manage database schema changes.

### Apply existing migrations

```bash
flask --app 'anatomy_resource:create_app("development")' db upgrade
```

### Create a new migration

After modifying a SQLAlchemy model, generate a migration:

```bash
flask --app 'anatomy_resource:create_app("development")' db migrate -m "Describe your changes"
```

Review the generated migration before applying it:

```bash
flask --app 'anatomy_resource:create_app("development")' db upgrade
```

### Verify database schema consistency

```bash
flask --app 'anatomy_resource:create_app("development")' db check
```

### Database structure

The application contains two primary database tables:

- users
- anatomy_entries

A user can own multiple anatomy entries. Each anatomy entry belongs to one user through the user_id foreign key.

SQLite foreign key enforcement is enabled through a SQLAlchemy connection event.

Anatomy entries include creation and update timestamps, publication status, and optional image metadata.

## Running the Application

Start the development server:

```bash
flask --app 'anatomy_resource:create_app("development")' run --host 127.0.0.1 --port 5001
```

The API is available at:

http://127.0.0.1:5001

### Health check

```bash
curl -i http://127.0.0.1:5001/ping
```

Expected response:

```text
HTTP/1.1 200 OK

pong
```

## API Endpoints

### Authentication

| Method | Endpoint | Access |
|---|---|---|
| POST | /auth/register | Public |
| POST | /auth/admin_register | Valid invitation code required |
| POST | /auth/login | Public |
| GET | /auth/me | Authenticated |
| PATCH | /auth/me | Authenticated |
| GET | /auth/editor-dashboard | Content Editor |

### Anatomy Entries

| Method | Endpoint | Access |
|---|---|---|
| GET | /anatomy_entries/ | Public, published entries only |
| GET | /anatomy_entries/<entry_id> | Public, published entries only |
| GET | /anatomy_entries/mine | Authenticated, owned entries only |
| POST | /anatomy_entries/ | Content Editor |
| PUT | /anatomy_entries/<entry_id> | Content Editor and entry owner |
| DELETE | /anatomy_entries/<entry_id> | Content Editor and entry owner |

The PUT endpoint supports partial updates to existing anatomy entries.

## Authentication

The application uses JSON Web Tokens for stateless authentication.

Users receive an access token after successfully logging in.

Protected requests must include the following header:

```text
Authorization: Bearer YOUR_ACCESS_TOKEN
```

Example:

```bash
curl -i http://127.0.0.1:5001/auth/me \
-H "Authorization: Bearer $TOKEN"
```

Missing, invalid, tampered, and expired access tokens return HTTP 401.

Passwords are stored as secure hashes rather than plaintext.

JWT expiration limits the amount of time an issued token remains usable. The current implementation does not maintain a token revocation list, so an issued token cannot be individually revoked through logout.

## Authorization

The application supports two user roles:

### User

- Access published anatomy content.
- Access and update their own profile.
- Access their own anatomy entry listing.
- Cannot create, update, or delete anatomy entries.

### Content Editor

- Includes standard authenticated user permissions.
- Create anatomy entries.
- Update their own anatomy entries.
- Delete their own anatomy entries.
- Access editor-specific functionality.

Content Editor registration requires a valid invitation code.

If no invitation code is configured, editor registration returns HTTP 503.

Authorization checks use the authenticated user's database record to determine their current role.

## Resource Ownership

Anatomy entries are associated with the authenticated user through the user_id foreign key.

Ownership is assigned by the server when an anatomy entry is created. Client-supplied ownership values cannot override the authenticated user's identity.

Content Editors cannot update or delete anatomy entries belonging to another user.

Unauthorized modification attempts return HTTP 403.

The /anatomy_entries/mine endpoint returns entries belonging only to the authenticated user, including unpublished entries.

Public anatomy endpoints return published entries only.

These restrictions help prevent Broken Object Level Authorization (BOLA) vulnerabilities.

## Standardized Error Contract

API errors covered by the error contract use a consistent JSON structure:

```json
{
    "code": "ERROR_CODE",
    "message": "Human-readable explanation"
}
```

The code field provides a stable identifier that frontend applications can use for error handling.

The message field provides additional information about the failure.

### Supported Error Codes

| HTTP Status | Error Code | Description |
|---|---|---|
| 400 | VALIDATION_ERROR | Invalid request data |
| 401 | UNAUTHORIZED | Missing or invalid authentication |
| 403 | FORBIDDEN | Insufficient permissions |
| 404 | NOT_FOUND | Requested resource does not exist or is not publicly available |
| 405 | METHOD_NOT_ALLOWED | Unsupported HTTP method |
| 409 | CONFLICT | Conflict with existing resource data |
| 500 | INTERNAL_SERVER_ERROR | Unexpected server failure |
| 503 | SERVICE_UNAVAILABLE | Required service or functionality is unavailable |

Centralized Flask error handlers provide consistent responses for these HTTP errors.

Custom JWT callbacks normalize authentication errors to HTTP 401.

Unexpected server errors return a generic message instead of exposing internal exception details.

The centralized 500 handler also rolls back the database session.

### Validation Error Example

HTTP 400:

```json
{
    "code": "VALIDATION_ERROR",
    "message": "A valid JSON object is required"
}
```

### Missing Authentication Example

HTTP 401:

```json
{
    "code": "UNAUTHORIZED",
    "message": "Missing Authorization Header"
}
```

### Invalid Token Example

HTTP 401:

```json
{
    "code": "UNAUTHORIZED",
    "message": "Invalid or tampered token"
}
```

### Expired Token Example

HTTP 401:

```json
{
    "code": "UNAUTHORIZED",
    "message": "Token has expired"
}
```

### Ownership Violation Example

HTTP 403:

```json
{
    "code": "FORBIDDEN",
    "message": "You do not have permission to modify this anatomy entry"
}
```

### Missing Anatomy Entry Example

HTTP 404:

```json
{
    "code": "NOT_FOUND",
    "message": "Anatomy entry not found"
}
```

### Duplicate Email Example

HTTP 409:

```json
{
    "code": "CONFLICT",
    "message": "email already in use"
}
```

### Internal Server Error Example

HTTP 500:

```json
{
    "code": "INTERNAL_SERVER_ERROR",
    "message": "An unexpected server error occurred"
}
```

### Unavailable Editor Registration Example

HTTP 503:

```json
{
    "code": "SERVICE_UNAVAILABLE",
    "message": "Editor registration is unavailable"
}
```

## Request Validation

The API validates incoming request data before processing authentication or modifying database records.

Validation includes:

- Required JSON object structure
- Required fields
- String data types
- Non-empty string values
- Boolean publication status
- Registration password length requirements
- Duplicate email and username checks
- Restrictions on editable profile fields

Email addresses are normalized before authentication.

Passwords are verified exactly as entered and are not normalized.

Invalid request data returns HTTP 400 rather than causing unexpected server exceptions.

## Security and Validation Testing

The following results were verified through manual curl requests and Flask test-client checks during development.

### JWT and Authentication Tests

| Test | Expected Status | Result |
|---|---|---|
| Missing access token | 401 | Passed |
| Invalid or tampered token | 401 | Passed |
| Expired access token | 401 | Passed |
| Valid access token | 200 | Passed |
| Invalid token identity | 401 | Passed |
| Nonexistent user accessing editor endpoint | 404 | Passed |
| Incorrect login credentials | 401 | Passed |
| Valid login credentials | 200 | Passed |

### Login Validation Tests

| Test | Expected Status | Result |
|---|---|---|
| Integer email | 400 | Passed |
| Null email | 400 | Passed |
| Integer password | 400 | Passed |
| Missing email | 400 | Passed |
| Missing password | 400 | Passed |
| Malformed JSON | 400 | Passed |
| JSON array | 400 | Passed |

An original login validation bug caused integer email values to produce HTTP 500.

The issue was corrected by validating the JSON structure and field types before calling string methods.

The original failing request was repeated and successfully returned HTTP 400. Valid login requests continued to return HTTP 200.

### Registration and Authorization Tests

| Test | Expected Status | Result |
|---|---|---|
| Duplicate email | 409 | Passed |
| Duplicate username | 409 | Passed |
| Invalid editor invitation code | 403 | Passed |
| Missing editor invitation configuration | 503 | Passed |
| Regular user accessing editor dashboard | 403 | Passed |
| Regular user attempting to create anatomy content | 403 | Passed |
| Attempted profile role escalation | 400 | Passed |

### Anatomy Validation and Ownership Tests

| Test | Expected Status | Result |
|---|---|---|
| Missing required anatomy fields | 400 | Passed |
| Malformed anatomy JSON | 400 | Passed |
| Anatomy JSON array | 400 | Passed |
| Invalid publication status type | 400 | Passed |
| Invalid update field type | 400 | Passed |
| Successful entry creation | 201 | Passed |
| Successful owner update | 200 | Passed |
| Non-owner update attempt | 403 | Passed |
| Non-owner deletion attempt | 403 | Passed |
| Entry preserved after unauthorized deletion | 200 | Passed |
| Successful owner deletion | 204 | Passed |
| Access deleted anatomy entry | 404 | Passed |

### Centralized Error Handler Tests

| HTTP Status | Result |
|---|---|
| 400 | Passed |
| 401 | Passed |
| 403 | Passed |
| 404 | Passed |
| 405 | Passed |
| 409 | Passed |
| 500 | Passed |
| 503 | Passed |

Temporary Flask test-client routes were used to independently verify centralized error handlers without adding permanent testing endpoints.

### Python Syntax Verification

```bash
python -m compileall -q anatomy_resource
```

Result: Passed without reported syntax errors.

## Example Security Tests

### Access a protected route without authentication

```bash
curl -i http://127.0.0.1:5001/auth/me
```

Expected: HTTP 401.

### Access a protected route with an invalid token

```bash
curl -i http://127.0.0.1:5001/auth/me \
-H "Authorization: Bearer abc.def.ghi"
```

Expected: HTTP 401.

### Attempt to update another editor's anatomy entry

```bash
curl -i -X PUT http://127.0.0.1:5001/anatomy_entries/3 \
-H "Authorization: Bearer $TOKEN_B" \
-H "Content-Type: application/json" \
-d '{"title":"Unauthorized Update Test"}'
```

Expected: HTTP 403 when TOKEN_B belongs to an editor who does not own entry 3.

### Attempt to escalate privileges

```bash
curl -i -X PATCH http://127.0.0.1:5001/auth/me \
-H "Authorization: Bearer $TOKEN" \
-H "Content-Type: application/json" \
-d '{"role":"content_editor"}'
```

Expected: HTTP 400.

### Submit invalid login data

```bash
curl -i -X POST http://127.0.0.1:5001/auth/login \
-H "Content-Type: application/json" \
-d '{"email":123,"password":"TestPassword123!"}'
```

Expected: HTTP 400.

## Development Status

Implemented and manually verified:

- Application factory and environment configuration
- Blueprint-based routing
- Database models and migrations
- User registration and authentication
- JWT error handling
- Role-based authorization
- Resource ownership enforcement
- Anatomy entry CRUD operations
- Request validation
- Standardized API error responses

Future development includes:

- Automated regression testing
- Interactive anatomy frontend
- Image upload and image management functionality
- Expanded anatomy educational content
- Production deployment verification
