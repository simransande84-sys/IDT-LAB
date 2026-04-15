# Deployment Guide: FabPlanner to DigitalOcean

This guide outlines how to deploy the FabPlanner Django application to a standard DigitalOcean Ubuntu Droplet using **Gunicorn**, **Nginx**, and **PostgreSQL**.

## Architecture
- **Web Server:** Nginx (Handles HTTP/HTTPS routing, serves static files easily)
- **Application Server:** Gunicorn (Interacts with Django)
- **Database:** PostgreSQL (Scalable production-grade database)

---

## Step 1: Server Setup (DigitalOcean)

1. **Create a Droplet** in DigitalOcean.
   - **Image:** Ubuntu 22.04 LTS
   - **Plan:** Basic ($5 or $6 / month is fine for starting)
   - Configure SSH Keys and launch.
2. **Access your server via SSH:**
   ```bash
   ssh root@your_droplet_ip
   ```
3. **Update Packages & Install Dependencies:**
   ```bash
   sudo apt update
   sudo apt install python3-pip python3-dev libpq-dev postgresql postgresql-contrib nginx curl
   ```

## Step 2: PostgreSQL Database Configuration

Production projects should use PostgreSQL instead of SQLite.

1. **Log into Postgres session:**
   ```bash
   sudo -u postgres psql
   ```
2. **Create Database & User:**
   ```sql
   CREATE DATABASE fab_system_db;
   CREATE USER fabuser WITH PASSWORD 'strong_secure_password';
   ALTER ROLE fabuser SET client_encoding TO 'utf8';
   ALTER ROLE fabuser SET default_transaction_isolation TO 'read committed';
   ALTER ROLE fabuser SET timezone TO 'UTC';
   GRANT ALL PRIVILEGES ON DATABASE fab_system_db TO fabuser;
   \q
   ```

## Step 3: Application Setup

1. **Clone the Repo:**
   ```bash
   git clone <your-repository-url> /var/www/fab_system
   cd /var/www/fab_system
   ```

2. **Virtual Environment Setup:**
   ```bash
   sudo apt install python3-venv
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install Core & Production Dependencies:**
   ```bash
   pip install django gunicorn psycopg2-binary reportlab pandas openpyxl
   ```

4. **Update `settings.py` for Production:**
   - In `fab_system/settings.py` ensure:
     ```python
     DEBUG = False
     ALLOWED_HOSTS = ['your_domain.com', 'your_droplet_ip']
     ```
   - Swap the database config to PostgreSQL:
     ```python
     DATABASES = {
         'default': {
             'ENGINE': 'django.db.backends.postgresql_psycopg2',
             'NAME': 'fab_system_db',
             'USER': 'fabuser',
             'PASSWORD': 'strong_secure_password',
             'HOST': 'localhost',
             'PORT': '',
         }
     }
     ```
     *(Note: Best practice is keeping sensitive credentials in `.env` variables)*
   
5. **Migrate & Collect Static Files:**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   python manage.py collectstatic
   ```

## Step 4: Gunicorn Application Server

1. **Create a Gunicorn systemd service:**
   ```bash
   sudo nano /etc/systemd/system/gunicorn.service
   ```
2. **Paste configuration:**
   ```ini
   [Unit]
   Description=gunicorn daemon
   After=network.target

   [Service]
   User=root
   Group=www-data
   WorkingDirectory=/var/www/fab_system
   ExecStart=/var/www/fab_system/venv/bin/gunicorn --access-logfile - --workers 3 --bind unix:/var/www/fab_system/fab_system.sock fab_system.wsgi:application

   [Install]
   WantedBy=multi-user.target
   ```
3. **Start and enable Gunicorn:**
   ```bash
   sudo systemctl start gunicorn
   sudo systemctl enable gunicorn
   ```

## Step 5: Nginx Web Server

1. **Create an Nginx configuration file:**
   ```bash
   sudo nano /etc/nginx/sites-available/fab_system
   ```
2. **Paste configuration:**
   ```nginx
   server {
       listen 80;
       server_name your_domain.com your_droplet_ip;

       location = /favicon.ico { access_log off; log_not_found off; }
       
       location /static/ {
           root /var/www/fab_system;
       }

       location / {
           include proxy_params;
           proxy_pass http://unix:/var/www/fab_system/fab_system.sock;
       }
   }
   ```
3. **Enable configuration and restart Nginx:**
   ```bash
   sudo ln -s /etc/nginx/sites-available/fab_system /etc/nginx/sites-enabled
   sudo nginx -t
   sudo systemctl restart nginx
   ```

## Step 6: Setting up SSL/HTTPS (Optional but Highly Recommended)

Run Certbot to automatically fetch and configure Let's Encrypt SSL.
```bash
sudo snap install core; sudo snap refresh core
sudo snap install --classic certbot
sudo ln -s /snap/bin/certbot /usr/bin/certbot
sudo certbot --nginx -d your_domain.com
```

### ✅ You're live! Access the application via your IP address or domain name.
