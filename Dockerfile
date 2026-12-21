# Using lightweight Python 3.11 Linux img
FROM python:3.11-slim

# Seting the working dir inside the container to /app
WORKDIR /app

# Copying requirements.txt to the user system
COPY app/requirements.txt .

# Install flask , MySql connector , Gunicorn ( don't save cache files so the image got small
RUN pip install --no-cache-dir -r requirements.txt

# Copying backend and frontend inside the container
COPY app/ .

# The flask and gunicorn server listens on port 5000
EXPOSE 5000

# Starting production Gunicorn web server on port 5000
CMD ["gunicorn","--bind","0.0.0.0:5000","app:app"]
