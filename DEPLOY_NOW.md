# 🚀 Travel Buddy - Quick Deploy Guide

## Fastest Deployment: Render.com (Recommended)

### Step 1: Prepare Your Repository
```bash
# Make sure all files are committed
git add .
git commit -m "Ready for deployment"
git push origin main
```

### Step 2: Deploy to Render

1. **Go to [render.com](https://render.com)** and sign up/login

2. **Create PostgreSQL Database**
   - Click "New +" → "PostgreSQL"
   - Name: `travelbuddy-db`
   - Plan: Free (or paid)
   - Click "Create Database"
   - **Copy the connection details** (you'll need them)

3. **Create Redis Instance**
   - Click "New +" → "Redis"
   - Name: `travelbuddy-redis`
   - Plan: Free
   - Click "Create Redis"

4. **Deploy Web Service**
   - Click "New +" → "Web Service"
   - Connect your Git repository
   - Settings:
     - **Name**: `travelbuddy-api`
     - **Region**: Choose closest to you
     - **Branch**: `main`
     - **Root Directory**: `travelbuddy`
     - **Environment**: `Python 3`
     - **Build Command**: 
       ```bash
       pip install -r requirements.txt && python manage.py migrate && python manage.py collectstatic --noinput
       ```
     - **Start Command**:
       ```bash
       gunicorn travelbuddy.wsgi:application --bind 0.0.0.0:$PORT
       ```

5. **Add Environment Variables**
   Click "Environment" tab and add:
   ```
   DJANGO_SECRET_KEY=<generate-random-key>
   DJANGO_DEBUG=False
   DJANGO_ENV=production
   DJANGO_ALLOWED_HOSTS=<your-app-name>.onrender.com
   MYSQL_DATABASE=<from-postgres-connection>
   MYSQL_USER=<from-postgres-connection>
   MYSQL_PASSWORD=<from-postgres-connection>
   MYSQL_HOST=<from-postgres-connection>
   MYSQL_PORT=5432
   REDIS_HOST=<from-redis-connection>
   REDIS_PORT=<from-redis-connection>
   EMAIL_HOST=smtp.gmail.com
   EMAIL_PORT=587
   EMAIL_HOST_USER=your-email@gmail.com
   EMAIL_HOST_PASSWORD=your-app-password
   EMAIL_USE_TLS=True
   ```

   **To generate SECRET_KEY:**
   ```bash
   python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
   ```

6. **Deploy!**
   - Click "Create Web Service"
   - Wait 5-10 minutes for build
   - Your app will be live at `https://your-app-name.onrender.com`

7. **Post-Deployment Setup**
   ```bash
   # SSH into your Render service (or use Render Shell)
   python manage.py createsuperuser
   python manage.py load_sample_data  # Optional
   ```

### Step 3: Verify Deployment

- ✅ API Docs: `https://your-app.onrender.com/api/docs/`
- ✅ Admin Panel: `https://your-app.onrender.com/admin/`
- ✅ Test Registration: `POST /api/accounts/register/`

---

## Alternative: Heroku Deployment

### Quick Deploy to Heroku

```bash
# Install Heroku CLI first: https://devcenter.heroku.com/articles/heroku-cli

heroku login
heroku create travelbuddy-app
heroku addons:create cleardb:ignite
heroku addons:create heroku-redis:hobby-dev

# Set environment variables
heroku config:set DJANGO_SECRET_KEY=$(python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())')
heroku config:set DJANGO_DEBUG=False
heroku config:set DJANGO_ENV=production

# Deploy
git push heroku main

# Run migrations
heroku run python manage.py migrate
heroku run python manage.py createsuperuser
```

---

## Alternative: Docker Deployment

### Using Docker Compose (Local/Server)

```bash
cd travelbuddy
docker-compose up -d
docker-compose exec web python manage.py migrate
docker-compose exec web python manage.py createsuperuser
```

Access at: `http://localhost`

---

## 🔐 Security Checklist

Before going live, ensure:

- [x] `DJANGO_DEBUG=False` in production
- [x] Strong `DJANGO_SECRET_KEY` (50+ chars)
- [x] `ALLOWED_HOSTS` set to your domain
- [x] Database credentials secure
- [x] Email service configured
- [x] HTTPS enabled (Render/Heroku do this automatically)

---

## 📊 Post-Deployment

1. **Create Admin User**
   ```bash
   python manage.py createsuperuser
   ```

2. **Load Sample Data** (Optional)
   ```bash
   python manage.py load_sample_data
   ```

3. **Test Your Deployment**
   - Visit `/api/docs/` for API documentation
   - Visit `/admin/` and login
   - Test registration flow
   - Test trip matching: `GET /api/trips/match/`

---

## 🆘 Need Help?

- Check logs: Render Dashboard → Your Service → Logs
- Review: `docs/DEPLOYMENT_GUIDE.md` for detailed instructions
- Django Deployment: https://docs.djangoproject.com/en/stable/howto/deployment/

---

## 🎉 You're Live!

Your Travel Buddy app is now deployed and ready for travelers! 🧳✈️

