# Dockerfile

# pull the official python image
FROM python:3.11.1-slim

# set work directory
WORKDIR /app

# set env variables
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

# install OS dependencies for wapiti (and build tools)
RUN apt-get update && apt-get install -y \
    gcc \
    libpq-dev \
    libxml2-dev \
    libxslt-dev \
    libssl-dev \
    libffi-dev \
    python3-dev \
    && rm -rf /var/lib/apt/lists/*

# install wapiti from pip
RUN pip install --upgrade pip setuptools wheel
RUN pip install wapiti3

# install your python dependencies
COPY requirements.txt .
RUN pip install -r requirements.txt

# copy project files
COPY . .

# set default command (optional)
CMD ["python", "main.py"]