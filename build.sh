
#!/usr/bin/env bash

# Stop the deployment if any command fails.
set -o errexit

# Install project dependencies.
pip install -r requirements.txt

# Collect static files for WhiteNoise.
python manage.py collectstatic --no-input

# Apply pending database migrations.
python manage.py migrate --noinput
