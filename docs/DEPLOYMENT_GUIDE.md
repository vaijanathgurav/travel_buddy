# Travel Buddy - Deployment Guide

This guide covers deploying Travel Buddy to various cloud platforms.

## 🚀 Quick Deploy Options

### Option 1: Render (Recommended - Easiest)

1. **Create a Render Account**
   - Go to [render.com](https://render.com)
   - Sign up for free account

2. **Create Database**
   - New → PostgreSQL (or MySQL)
   - Name: `travelbuddy-db`
   - Note the connection details

3. **Create Redis Instance**
   - New → Redis
   - Name: `travelbuddy-redis`
   - Plan: Free tier

4. **Deploy Web Service**
   - New → Web Service
   - Connect your Git repository
   - Settings:
     - **Build Command**: `pip install -r requirements.txt && python manage.py migrate && python manage.py collectstatic --noinput`
     - **Start Command**: `gunicorn travelbuddy.wsgi:application --bind 0.0.0.0:$PORT`
     - **Environment**: Python 3
   - Add Environment Variables:
     ```
     DJANGO_SECRET_KEY=<generate-secret-key>
     DJANGO_DEBUG=False
     DJANGO_ALLOWED_HOSTS=<your-render-url.onrender.com>
     MYSQL_DATABASE=<from-database>
     MYSQL_USER=<from-database>
     MYSQL_PASSWORD=<from-database>
     MYSQL_HOST=<from-database>
     MYSQL_PORT=<from-database>
     REDIS_HOST=<from-redis>
     REDIS_PORT=<from-redis>
     EMAIL_HOST=<your-smtp-host>
     EMAIL_HOST_USER=<your-email>
     EMAIL_HOST_PASSWORD=<your-password>
     ```

5. **Deploy**
   - Click "Create Web Service"
   - Wait for build to complete
   - Your app will be live!

### Option 2: Heroku

1. **Install Heroku CLI**
   ```bash
   # Download from https://devcenter.heroku.com/articles/heroku-cli
   ```

2. **Login and Create App**
   ```bash
   heroku login
   heroku create travelbuddy-app
   ```

3. **Add Add-ons**
   ```bash
   heroku addons:create cleardb:ignite  # MySQL
   heroku addons:create heroku-redis:hobby-dev  # Redis
   ```

4. **Set Environment Variables**
   ```bash
   heroku config:set DJANGO_SECRET_KEY=$(python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())')
   heroku config:set DJANGO_DEBUG=False
   heroku config:set DJANGO_ALLOWED_HOSTS=travelbuddy-app.herokuapp.com
   ```

5. **Deploy**
   ```bash
   git push heroku main
   heroku run python manage.py migrate
   heroku run python manage.py createsuperuser
   ```

### Option 3: AWS EC2

1. **Launch EC2 Instance**
   - Choose Ubuntu 22.04 LTS
   - t2.micro (free tier eligible)
   - Configure security group (open ports 22, 80, 443, 8000)

2. **SSH into Instance**
   ```bash
   ssh -i your-key.pem ubuntu@your-ec2-ip
   ```

3. **Install Dependencies**
   ```bash
   sudo apt update
   sudo apt install python3-pip python3-venv nginx mysql-server redis-server -y
   ```

4. **Setup Application**
   ```bash
   git clone <your-repo>
   cd travelbuddy
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

5. **Configure MySQL**
   ```bash
   sudo mysql
   CREATE DATABASE travelbuddy;
   CREATE USER 'travelbuddy'@'localhost' IDENTIFIED BY 'your-password';
   GRANT ALL PRIVILEGES ON travelbuddy.* TO 'travelbuddy'@'localhost';
   FLUSH PRIVILEGES;
   EXIT;
   ```

6. **Run Migrations**
   ```bash
   python manage.py migrate
   python manage.py collectstatic --noinput
   python manage.py createsuperuser
   ```

7. **Setup Gunicorn Service**
   Create `/etc/systemd/system/travelbuddy.service`:
   ```ini
   [Unit]
   Description=Travel Buddy Gunicorn
   After=network.target

   [Service]
   User=ubuntu
   Group=www-data
   WorkingDirectory=/home/ubuntu/travelbuddy
   Environment="PATH=/home/ubuntu/travelbuddy/venv/bin"
   ExecStart=/home/ubuntu/travelbuddy/venv/bin/gunicorn travelbuddy.wsgi:application --bind 0.0.0.0:8000 --workers 3

   [Install]
   WantedBy=multi-user.target
   ```

8. **Start Service**
   ```bash
   sudo systemctl start travelbuddy
   sudo systemctl enable travelbuddy
   ```

9. **Configure Nginx**
   Create `/etc/nginx/sites-available/travelbuddy`:
   ```nginx
   server {
       listen 80;
       server_name your-domain.com;

       location / {
           proxy_pass http://127.0.0.1:8000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
           proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
           proxy_set_header X-Forwarded-Proto $scheme;
       }

       location /static/ {
           alias /home/ubuntu/travelbuddy/staticfiles/;
       }

       location /media/ {
           alias /home/ubuntu/travelbuddy/media/;
       }
   }
   ```

   ```bash
   sudo ln -s /etc/nginx/sites-available/travelbuddy /etc/nginx/sites-enabled/
   sudo nginx -t
   sudo systemctl restart nginx
   ```

### Option 4: Docker Deployment

1. **Build Image**
   ```bash
   docker build -t travelbuddy:latest .
   ```

2. **Run Container**
   ```bash
   docker run -d \
     -p 8000:8000 \
     -e DJANGO_SECRET_KEY=your-secret-key \
     -e MYSQL_HOST=your-mysql-host \
     -e MYSQL_DATABASE=travelbuddy \
     -e MYSQL_USER=travelbuddy \
     -e MYSQL_PASSWORD=your-password \
     --name travelbuddy \
     travelbuddy:latest
   ```

3. **Run Migrations**
   ```bash
   docker exec travelbuddy python manage.py migrate
   docker exec travelbuddy python manage.py createsuperuser
   ```

## 🔐 Security Checklist

Before going live:

- [ ] Set `DJANGO_DEBUG=False`
- [ ] Generate strong `DJANGO_SECRET_KEY`
- [ ] Configure `ALLOWED_HOSTS` with your domain
- [ ] Enable HTTPS/SSL
- [ ] Set secure database passwords
- [ ] Configure CORS origins properly
- [ ] Set up email service (SMTP)
- [ ] Enable Django security middleware
- [ ] Set up backup strategy for database
- [ ] Configure logging and monitoring

## 📊 Post-Deployment

1. **Create Superuser**
   ```bash
   python manage.py createsuperuser
   ```

2. **Load Sample Data (Optional)**
   ```bash
   python manage.py load_sample_data
   ```

3. **Verify Deployment**
   - Check API: `https://your-domain.com/api/docs/`
   - Check Admin: `https://your-domain.com/admin/`
   - Test registration flow
   - Test trip matching

## 🔧 Environment Variables Reference

```bash
# Required
DJANGO_SECRET_KEY=<secret-key>
DJANGO_DEBUG=False
DJANGO_ALLOWED_HOSTS=your-domain.com

# Database
MYSQL_DATABASE=travelbuddy
MYSQL_USER=travelbuddy
MYSQL_PASSWORD=<password>
MYSQL_HOST=<host>
MYSQL_PORT=3306

# Redis (for WebSocket chat)
REDIS_HOST=<host>
REDIS_PORT=6379

# Email (for OTP)
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=<your-email>
EMAIL_HOST_PASSWORD=<app-password>
EMAIL_USE_TLS=True

# Optional
OTP_EXPIRY_MINUTES=10
CACHE_TTL=300
```

## 🐛 Troubleshooting

### Database Connection Issues
- Verify database credentials
- Check firewall rules
- Ensure database is accessible from your server

### Static Files Not Loading
- Run `python manage.py collectstatic`
- Check `STATIC_ROOT` and `STATIC_URL` settings
- Verify web server configuration

### WebSocket Not Working
- Ensure Redis is running
- Check `CHANNEL_LAYERS` configuration
- Verify ASGI server is running (Daphne/Uvicorn)

### Email Not Sending
- Verify SMTP credentials
- Check spam folder
- Use Mailtrap for testing
- For Gmail, use App Password (not regular password)

## 📞 Support

For deployment issues, check:
- Django deployment checklist: https://docs.djangoproject.com/en/stable/howto/deployment/checklist/
- Platform-specific documentation
- Application logs: `heroku logs --tail` or platform equivalent

