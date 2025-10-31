# File Sharing Platform

A full-stack file sharing and collaboration platform inspired by Google Drive.

[한국어 문서](README.ko.md) | [English](README.md)

## Features

### Authentication & User Management
- User registration and login with JWT authentication
- Secure password hashing with bcrypt
- Token refresh mechanism for enhanced security

### File Management
- File upload/download (max 500MB)
- Support for multiple file types (images, videos, audio, documents)
- File search by filename
- File metadata management (rename, update)
- File streaming for media files
- Automatic file type detection

### Collaboration & Sharing
- Public/Private file settings
- Fine-grained permission system (READ/WRITE)
- Share files with specific users
- Public share links with optional expiration
- Share links work without authentication

## Tech Stack

### Backend
- **Python 3.12**
- **FastAPI** (with fastapi[standard])
- **SQLAlchemy 2.0** (async ORM)
- **SQLite** with aiosqlite (async driver)
- **JWT Authentication** (pyjwt)
- **bcrypt** for password hashing
- **aiofiles** for async file operations

### Frontend
- **React 19.1.1**
- **Vite** (build tool & dev server)
- **React Router** for client-side routing
- **Axios** for API communication
- **ES6+** / JSX

## Project Structure

```
file-sharing-platform/
├── backend/                    # FastAPI backend
│   ├── main.py                # Application entry point
│   ├── app/
│   │   ├── models/            # SQLAlchemy models
│   │   │   ├── user.py
│   │   │   ├── file.py
│   │   │   ├── file_permission.py
│   │   │   ├── shared_link.py
│   │   │   └── refresh_token.py
│   │   ├── schemas/           # Pydantic schemas
│   │   │   ├── requests/      # Request DTOs
│   │   │   └── responses/     # Response DTOs
│   │   ├── routers/           # API endpoints
│   │   │   ├── auth.py
│   │   │   ├── files.py
│   │   │   ├── permissions.py
│   │   │   └── shared_links.py
│   │   ├── services/          # Business logic
│   │   │   ├── user_service.py
│   │   │   ├── file_service.py
│   │   │   ├── permission_service.py
│   │   │   └── shared_link_service.py
│   │   ├── auth/              # Authentication
│   │   │   ├── jwt.py
│   │   │   ├── password.py
│   │   │   └── dependencies.py
│   │   ├── database.py        # Database configuration
│   │   └── config.py          # Settings management
│   ├── requirements.txt
│   ├── .env
│   └── uploads/               # Uploaded files storage
├── frontend/                   # React frontend
│   ├── src/
│   │   ├── main.jsx           # React app entry
│   │   ├── App.jsx            # Main component
│   │   ├── api/
│   │   │   └── client.js      # Axios API client
│   │   └── components/
│   │       ├── Login.jsx
│   │       ├── FileUpload.jsx
│   │       ├── FileList.jsx
│   │       ├── FileEdit.jsx
│   │       ├── FilePreview.jsx
│   │       └── FilePermissions.jsx
│   ├── package.json
│   ├── vite.config.js
│   └── .env
└── README.md
```

## Getting Started

### Backend Setup

1. Navigate to backend directory:
```bash
cd backend
```

2. Create virtual environment:
```bash
python -m venv venv
venv\Scripts\activate  # Windows
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create `.env` file with the following content:
```env
DATABASE_URL=sqlite+aiosqlite:///./file_sharing.db
SECRET_KEY=your-secret-key-change-this-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
MAX_FILE_SIZE=524288000
UPLOAD_DIR=uploads
```

5. Run the server:
```bash
uvicorn main:app --reload
# or
fastapi dev main.py
```

Backend will run at: http://localhost:8000
API Documentation: http://localhost:8000/docs

### Frontend Setup

1. Navigate to frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Create `.env` file:
```env
VITE_API_BASE_URL=http://localhost:8000
```

4. Run the development server:
```bash
npm run dev
```

Frontend will run at: http://localhost:5173

### Test Account

A test account is pre-configured in the application:
- **Email**: `sans@sans.com`
- **Password**: `Test1234`

## API Endpoints

### Authentication
- `POST /auth/register` - Register new user
- `POST /auth/login` - Login and get JWT + refresh tokens
- `POST /auth/refresh` - Refresh access token
- `GET /auth/me` - Get current user info

### Files
- `POST /files/upload` - Upload file
- `GET /files/` - Get my files
- `GET /files/search?q=` - Search files
- `GET /files/{id}` - Get file info
- `GET /files/{id}/download` - Download file
- `GET /files/{id}/stream` - Stream file
- `PATCH /files/{id}` - Update file
- `DELETE /files/{id}` - Delete file

### Permissions
- `POST /files/{id}/permissions` - Add permission
- `GET /files/{id}/permissions` - List permissions
- `PATCH /files/{id}/permissions/{pid}` - Update permission
- `DELETE /files/{id}/permissions/{pid}` - Remove permission

### Shared Links
- `POST /files/{id}/shared-links` - Create shared link
- `GET /files/{id}/shared-links` - List shared links
- `GET /shared/{token}` - Get file by shared link (no auth)
- `GET /shared/{token}/download` - Download via shared link
- `GET /shared/{token}/stream` - Stream via shared link
- `PATCH /files/{id}/shared-links/{lid}/deactivate` - Deactivate link
- `DELETE /files/{id}/shared-links/{lid}` - Delete link

## Environment Variables

### Backend (`backend/.env`)
```env
DATABASE_URL=sqlite+aiosqlite:///./file_sharing.db
SECRET_KEY=your-secret-key-change-this-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
MAX_FILE_SIZE=524288000  # 500MB in bytes
UPLOAD_DIR=uploads
```

### Frontend (`frontend/.env`)
```env
VITE_API_BASE_URL=http://localhost:8000
```

## Database Models

### User
- id, email (unique), hashed_password, name, created_at
- Relationships: files, refresh_tokens

### File
- id, filename, original_filename, file_path, file_size, file_type, mime_type
- is_public, owner_id, created_at, updated_at
- File types: IMAGE, VIDEO, AUDIO, DOCUMENT, OTHER
- Relationships: owner, permissions, shared_links

### FilePermission
- id, file_id, user_id, permission (READ/WRITE), created_at
- Unique constraint on (file_id, user_id)

### SharedLink
- id, file_id, token (unique), is_active, created_at, expires_at
- Allows public access without authentication

### RefreshToken
- Supports token rotation for enhanced security

## Development Notes

### Backend
- Fully asynchronous with async/await
- SQLAlchemy 2.0 syntax
- Pydantic v2 for validation
- JWT with refresh token rotation
- Bcrypt for password hashing
- File upload validation (size, type, executables blocked)
- CORS enabled for development

### Frontend
- React 19 with modern hooks
- Vite for fast development and build
- Token-based authentication with local storage
- File preview for images, videos, audio
- Permission management UI
- Public sharing with link generation

## Security Features

- Password requirements (min 8 chars, uppercase, lowercase, digit)
- JWT token expiration (30 minutes default)
- Refresh token rotation
- Executable file upload blocked
- CORS configuration
- Secure password hashing with bcrypt

## License

MIT

## Author

Built with Claude Code
