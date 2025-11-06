FROM python:3.11-slim

RUN apt-get update && apt-get install -y --no-install-recommends \ 
    curl tar ca-certificates bash openssh-client &&     rm -rf /var/lib/apt/lists/*

# Install grype (keep exact command)
RUN curl -sSfL https://raw.githubusercontent.com/anchore/grype/main/install.sh |     sh -s -- -b /usr/local/bin

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . /app

RUN mkdir -p /data/work && chmod -R 755 /data

ENV PYTHONUNBUFFERED=1
