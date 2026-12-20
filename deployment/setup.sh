#!/bin/bash
set -euo pipefail
#
# This script should be run by a user who has "sudo" privilege
# (such as "ubuntu" on AWS EC2 or Compute Engine of Google Coud Platform).

# Optional: set timezone to US East
sudo timedatectl set-timezone America/New_York

# Package update
sudo apt-get update
sudo apt-get upgrade -y
sudo apt-get install -y emacs tree

# PostgreSQL client, which includes commands such as `psql`, `pg_dump`,
# `createuser`, `createdb`, `dropuser`, `dropdb`, etc.
sudo apt-get install -y postgresql-client

# "venv" module in Python 3.X
sudo apt-get install -y python3-venv

# Create venv
mkdir -p "$HOME/.venv"
python3 -m venv $HOME/.venv/adage
source $HOME/.venv/adage/bin/activate

# Clone code and install PyPI packages
cd || exit 1
if [ ! -d adage-backend ]; then
    git clone https://github.com/greenelab/adage-backend.git || exit 1
fi

# Upgrade pip, then install all required PyPI packages
pip install pip --upgrade
pip install -r $HOME/adage-backend/adage/requirements.txt

# Provision a protected config before collectstatic or starting services.
if [ ! -f "$HOME/adage-backend/adage/adage/config.yml" ]; then
    echo "Provision adage/adage/config.yml per README.md before continuing."
    exit 1
fi
python3 "$HOME/adage-backend/adage/manage.py" check --deploy
python3 "$HOME/adage-backend/adage/manage.py" shell -c \
    'from django.conf import settings; import sys; sys.exit("Disable debug before deployment" if settings.DEBUG else 0)'

# Create static directory and have it populated so that the Django REST
# Framework API view can be rendered correctly.
mkdir -p $HOME/www/api/static
python3 "$HOME/adage-backend/adage/manage.py" collectstatic --noinput || exit 1

##############################################################
#             Nginx & Certbot
##############################################################
# Install packages
sudo apt-get install -y nginx
sudo apt-get install -y certbot python3-certbot-nginx

# Install SSL certificate
EMAIL="team@greenelab.com"
DOMAIN_NAME="api-adage.greenelab.com"
sudo certbot certonly \
     --nginx \
     --noninteractive --no-eff-email --agree-tos \
     --email $EMAIL \
     --domains ${DOMAIN_NAME}

# Copy nginx config file
sudo rm -f /etc/nginx/sites-enabled/default
sudo cp $HOME/adage-backend/deployment/nginx.conf /etc/nginx/sites-available/adage.conf
cd /etc/nginx/sites-enabled/
sudo ln -sfn ../sites-available/adage.conf .

##############################################################
#      Install supervisor to manage gunicorn
##############################################################
# Install package
sudo apt-get install -y supervisor

# Copy supervisor config file
sudo cp $HOME/adage-backend/deployment/supervisor-adage.conf /etc/supervisor/conf.d/adage-gunicorn.conf

# Create gunicorn log file and set its ownership
sudo touch /var/log/supervisor/adage-gunicorn.log
sudo chown nobody:nogroup /var/log/supervisor/adage-gunicorn.log

# Restart Supervisor and Nginx
sudo nginx -t || exit 1
sudo systemctl restart supervisor
sudo systemctl restart nginx
