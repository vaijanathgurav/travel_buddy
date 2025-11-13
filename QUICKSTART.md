# Travel Buddy - Quick Start Guide

## 🚀 Getting Started

### Prerequisites
- Python 3.12+
- MySQL 8.0+ (or use SQLite for development)
- Redis (for WebSocket chat - optional for basic functionality)

### 1. Setup Virtual Environment

```bash
python -m venv venv
# Windows
.\venv\Scripts\Activate.ps1
# Linux/Mac
source venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment

Copy `travelbuddy/env.example` to `travelbuddy/.env` and update with your settings:

```bash
# For development with SQLite (no MySQL needed)
DJANGO_USE_SQLITE_FOR_TESTS=True
```

### 4. Database Setup

```bash
cd travelbuddy
python manage.py migrate
python manage.py createsuperuser
```

### 5. Load Sample Data (Optional)

```bash
python manage.py load_sample_data
```

### 6. Run Development Server

```bash
python manage.py runserver
```

The API will be available at `http://localhost:8000`
- API Documentation: `http://localhost:8000/api/docs/`
- Admin Panel: `http://localhost:8000/admin/`

## 📝 Key Features

### Authentication
- **Register**: `POST /api/accounts/register/`
- **Verify OTP**: `POST /api/accounts/verify/`
- **Login**: `POST /api/accounts/token/`
- **Profile**: `GET/PUT /api/accounts/me/`

### Trips
- **List/Search**: `GET /api/trips/`
- **Create**: `POST /api/trips/`
- **Match**: `GET /api/trips/match/` (requires auth, returns compatibility scores)
- **Publish**: `POST /api/trips/{id}/publish/`

### Groups
- **List**: `GET /api/groups/`
- **Create**: `POST /api/groups/`
- **Join**: `POST /api/groups/{id}/join/`
- **Leave**: `POST /api/groups/{id}/leave/`

### Chat
- **WebSocket**: `ws://localhost:8000/ws/chat/{chat_type}/{identifier}/`
  - `chat_type`: `group` or `direct`
  - `identifier`: group ID or user ID

### Reviews
- **List**: `GET /api/reviews/`
- **Create**: `POST /api/reviews/`

## 🧪 Testing

```bash
# Run all tests
python manage.py test

# Run specific app tests
python manage.py test accounts trips
```

## 📊 Admin Panel

Access the Django admin at `/admin/` to:
- Manage users and verifications
- View trips and requests
- Moderate groups and messages
- Review admin logs

## 🔧 Development Tips

1. **Use SQLite for quick testing**: Set `DJANGO_USE_SQLITE_FOR_TESTS=True` in `.env`
2. **Skip Redis for basic testing**: Chat features require Redis, but other features work without it
3. **Email setup**: Configure SMTP settings in `.env` for OTP emails (or use Mailtrap for testing)

## 📚 API Documentation

Full API documentation is available at `/api/docs/` when the server is running.

