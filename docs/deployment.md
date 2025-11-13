# Travel Buddy – Deployment Guide

## 1. Prerequisites
- Python 3.12+
- Node.js 18+ (optional for advanced frontend tooling)
- MySQL 8.x instance
- Redis 7.x instance (for Channels)
- SMTP provider credentials for email/OTP

## 2. Environment Configuration
1. Copy `travelbuddy/env.example` to `travelbuddy/.env` and set the values:
   ```bash
   DJANGO_SECRET_KEY=your-secret
   DJANGO_ALLOWED_HOSTS=travelbuddy.example.com
   MYSQL_HOST=your-mysql-host
   MYSQL_DATABASE=travelbuddy
  _MYSQL_USER=travelbuddy
   MYSQL_PASSWORD=secure-password
   REDIS_HOST=your-redis-host
   REDIS_PORT=6379
   EMAIL_HOST=smtp.yourprovider.com
   EMAIL_HOST_USER=apikey
   EMAIL_HOST_PASSWORD=secret
   ```
2. Configure frontend environment by updating `frontend/index.html` meta tag (`api-base-url`).

## 3. Backend Setup
```bash
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
python travelbuddy/manage.py migrate
python travelbuddy/manage.py loaddata travelbuddy/sample_data.json
python travelbuddy/manage.py collectstatic --no-input
```

## 4. Running Locally
```bash
python travelbuddy/manage.py runserver
```
- WebSockets are served via `ASGI` (`travelbuddy/asgi.py`). For production use Daphne/Uvicorn or Gunicorn with Uvicorn workers:
  ```bash
  uvicorn travelbuddy.asgi:application --host 0.0.0.0 --port 8000
  ```

## 5. Recommended Production Stack
- **Application**: Containerize with Docker; run Gunicorn + Uvicorn workers behind Nginx.
- **Database**: Managed MySQL service (AWS RDS, Azure Database for MySQL, etc.).
- **Cache/Channels**: Managed Redis (AWS ElastiCache, Azure Cache, Render Redis).
- **Static/Media**: Store in S3 or equivalent; serve via CloudFront/Cloudflare.
- **CI/CD**: GitHub Actions or similar to run tests, build images, and deploy.

## 6. Monitoring & Maintenance
- Enable Django logging to stdout; aggregate with CloudWatch/ELK.
- Set up health checks and alerts for database, Redis, and worker availability.
- Perform regular backups of the MySQL database and verify restore procedures.
- Review admin dashboard for flagged reviews and membership disputes.

