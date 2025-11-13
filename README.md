# Travel Buddy

Travel Buddy is a full-stack web platform that matches travelers with compatible companions based on destination, itinerary, interests, and budget. The system combines verified traveler profiles, trip discovery, group management, real-time chat, and an admin moderation dashboard.

## Features
- **Secure onboarding** with email/OTP verification (JWT auth).
- **Traveler profiles** capturing preferences, budget range, and interests.
- **Trip marketplace**: post, filter, and request to join adventures.
- **Group collaboration**: public/private groups, membership approvals.
- **Real-time chat** via WebSockets (Django Channels) with read receipts.
- **Notifications**: in-app alerts for trip requests, membership updates, and chat activity.
- **Ratings & reviews**: travelers provide feedback post-trip.
- **Admin dashboard**: monitor metrics, flag content, and log moderation actions.

## Project Structure
```
D:\
└── TB/
    ├── docs/                 # Requirements, design diagrams, deployment plan
    ├── frontend/             # Static frontend (HTML/CSS/JS)
    ├── travelbuddy/          # Django project
    │   ├── accounts/         # Custom user model + auth/OTP APIs
    │   ├── trips/            # Trip posting & matching
    │   ├── groups/           # Group management
    │   ├── chat/             # Messages, recipients, Channels consumer
    │   ├── reviews/          # Review system
    │   ├── notifications/    # Notification API
    │   ├── adminpanel/       # Admin moderation tools
    │   └── travelbuddy/      # Settings, URLs, ASGI routing
    ├── requirements.txt
    └── README.md
```

## 🚀 Quick Start

See [QUICKSTART.md](QUICKSTART.md) for detailed setup instructions.

### Basic Setup

```bash
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
copy travelbuddy\env.example travelbuddy\.env
python travelbuddy\manage.py migrate
python travelbuddy\manage.py createsuperuser
python travelbuddy\manage.py load_sample_data
python travelbuddy\manage.py runserver
```

**New Features Added:**
- ✅ Django Admin configured for all models
- ✅ Trip compatibility matching algorithm (`/api/trips/match/`)
- ✅ Sample data loader command (`load_sample_data`)
- ✅ Enhanced serializers with compatibility scores

> MySQL and Redis endpoints should be configured in `.env`. For quick local experiments, you can swap MySQL for SQLite by editing `travelbuddy/settings.py`.

## Frontend Preview
Open `frontend/index.html` in a browser to view a responsive landing page with trip discovery mockups and chat prototype. Update the meta tag `api-base-url` or set `window.TRAVEL_BUDDY_API_BASE_URL` to point to your backend.

## API Highlights
- `POST /api/accounts/register/` – create a traveler account and send OTP.
- `POST /api/accounts/verify/` – verify account via OTP.
- `POST /api/accounts/token/` – obtain JWT tokens.
- `GET /api/trips/` – search trips by destination, budget, or interest tags.
- `GET /api/trips/match/` – get trips with compatibility scores (requires auth).
- `POST /api/trip-requests/` – request to join a trip.
- `POST /api/trip-requests/{id}/approve/` – approve traveler (owner only).
- `POST /api/groups/{id}/join/` – join or request membership.
- `POST /api/messages/` – send group or direct messages (WebSocket companion route `ws/chat/<chat_type>/<uuid>/`).
- `GET /api/admin/logs/dashboard/` – admin metrics snapshot.

**Compatibility Scoring:**
The trip matching algorithm calculates scores (0-100) based on:
- Budget overlap (40%)
- Interest overlap (30%)
- Date availability (20%)
- User verification status (10%)

Comprehensive schema is available at `GET /api/schema/` (OpenAPI) and visual docs via `GET /api/docs/`.

## Testing
```bash
python travelbuddy\manage.py test
```

## 🚀 Deployment

**Quick Deploy Options:**

1. **Render.com** (Easiest) - See [DEPLOY_NOW.md](DEPLOY_NOW.md)
2. **Heroku** - See [DEPLOY_NOW.md](DEPLOY_NOW.md) 
3. **Docker** - Use `docker-compose.yml` included
4. **AWS EC2** - See `docs/DEPLOYMENT_GUIDE.md`

**Deployment Files Included:**
- ✅ `Procfile` - For Heroku/Render
- ✅ `Dockerfile` - For containerized deployment
- ✅ `docker-compose.yml` - Full stack with MySQL & Redis
- ✅ `render.yaml` - Render.com configuration
- ✅ `build.sh` - Build script
- ✅ `deploy.sh` - Deployment automation

**Quick Start (Render):**
1. Push code to GitHub
2. Connect to Render.com
3. Add database & Redis
4. Set environment variables
5. Deploy!

See [DEPLOY_NOW.md](DEPLOY_NOW.md) for step-by-step instructions.

## License
Proprietary – contact the author before redistribution or commercial use.

