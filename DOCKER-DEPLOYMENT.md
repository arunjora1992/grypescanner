# 🐳 Docker Deployment Guide - Grype Scanner

Complete Docker-based deployment for the modern Grype Scanner with React + FastAPI.

## 📋 Prerequisites

- **Docker**: Version 20.10 or higher
- **Docker Compose**: Version 2.0 or higher
- **Resources**: Minimum 4GB RAM, 10GB disk space

### Install Docker & Docker Compose

```bash
# Ubuntu/Debian
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo apt-get install docker-compose-plugin

# macOS (via Homebrew)
brew install docker docker-compose

# Verify installation
docker --version
docker-compose --version
```

## 🚀 Quick Start

### Option 1: Using Helper Scripts (Recommended)

```bash
# Start all services
./docker-start.sh

# Stop all services
./docker-stop.sh

# Restart all services
./docker-restart.sh

# View logs
./docker-logs.sh              # All services
./docker-logs.sh backend      # Specific service

# Clean up everything
./docker-clean.sh
```

### Option 2: Using Docker Compose Directly

```bash
# Build and start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose stop

# Stop and remove containers
docker-compose down

# Stop and remove everything (including volumes)
docker-compose down -v
```

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────┐
│                  Docker Network                  │
│                 (grype-network)                  │
│                                                  │
│  ┌──────────┐  ┌──────────┐  ┌──────────────┐  │
│  │ Frontend │  │ Backend  │  │   MongoDB    │  │
│  │  React   │──│ FastAPI  │──│   Database   │  │
│  │  :3000   │  │  :8001   │  │   :27017     │  │
│  └──────────┘  └──────────┘  └──────────────┘  │
│                      │                           │
│                      │                           │
│  ┌──────────┐  ┌──────────┐  ┌──────────────┐  │
│  │  Redis   │  │  Celery  │  │Elasticsearch │  │
│  │  :6379   │──│  Worker  │  │   :9200      │  │
│  └──────────┘  └──────────┘  └──────────────┘  │
│                                     │            │
│                              ┌──────────────┐   │
│                              │   Kibana     │   │
│                              │   :5601      │   │
│                              └──────────────┘   │
└─────────────────────────────────────────────────┘
```

## 📦 Services

### Core Services (Required)

| Service | Port | Description |
|---------|------|-------------|
| **frontend** | 3000 | React UI (nginx) |
| **backend** | 8001 | FastAPI REST API |
| **mongodb** | 27017 | Database |
| **redis** | 6379 | Task queue |
| **celery-worker** | - | Async scan processor |

### Optional Services

| Service | Port | Description |
|---------|------|-------------|
| **elasticsearch** | 9200 | Analytics storage |
| **kibana** | 5601 | Analytics visualization |

## ⚙️ Configuration

### Environment Variables

Create or edit `.env.docker`:

```env
# Security
SECRET_KEY=your-secret-key-here
ADMIN_USER=admin
ADMIN_PASSWORD=changeme

# Backend URL (change for production)
REACT_APP_BACKEND_URL=http://localhost:8001

# Optional: Custom ports
# FRONTEND_PORT=3000
# BACKEND_PORT=8001
```

### Custom Configuration

Edit `docker-compose.yml` to:
- Change ports
- Add/remove services
- Adjust resource limits
- Configure volumes

## 🔧 Development vs Production

### Development Setup

```bash
# Use volume mounts for hot-reloading
docker-compose up -d

# Code changes in ./backend and ./frontend will reflect automatically
```

### Production Setup

1. **Update environment variables**:
```bash
# Edit .env.docker
SECRET_KEY=strong-random-key-here
ADMIN_PASSWORD=strong-password
REACT_APP_BACKEND_URL=https://your-domain.com/api
```

2. **Build optimized images**:
```bash
docker-compose build --no-cache
```

3. **Use production compose file** (optional):
```bash
docker-compose -f docker-compose.prod.yml up -d
```

4. **Enable HTTPS** (recommended):
   - Use reverse proxy (nginx/traefik)
   - Add SSL certificates
   - Update CORS settings

## 📊 Monitoring

### Check Service Status

```bash
# View running containers
docker-compose ps

# Check service health
docker-compose ps | grep -E "(healthy|unhealthy)"

# View resource usage
docker stats
```

### View Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f mongodb

# Last 100 lines
docker-compose logs --tail=100 backend

# With timestamps
docker-compose logs -f -t backend
```

### Access Container Shell

```bash
# Backend
docker-compose exec backend bash

# MongoDB
docker-compose exec mongodb mongosh

# Redis
docker-compose exec redis redis-cli
```

## 🔍 Troubleshooting

### Services Won't Start

```bash
# Check what's using the ports
sudo lsof -i :3000  # Frontend
sudo lsof -i :8001  # Backend
sudo lsof -i :27017 # MongoDB

# Check logs for errors
docker-compose logs backend
docker-compose logs frontend

# Rebuild images
docker-compose build --no-cache
docker-compose up -d
```

### Backend Can't Connect to MongoDB

```bash
# Check MongoDB is healthy
docker-compose ps mongodb

# Test connection
docker-compose exec backend curl mongodb:27017

# Check MongoDB logs
docker-compose logs mongodb
```

### Frontend Can't Connect to Backend

1. **Check backend URL** in frontend container:
```bash
docker-compose exec frontend cat /usr/share/nginx/html/index.html | grep BACKEND_URL
```

2. **Update environment variable**:
```bash
# Edit .env.docker
REACT_APP_BACKEND_URL=http://localhost:8001

# Rebuild frontend
docker-compose build frontend
docker-compose up -d frontend
```

3. **Check CORS settings** in backend `.env`

### Port Already in Use

```bash
# Option 1: Change port in docker-compose.yml
services:
  frontend:
    ports:
      - "8080:80"  # Change 3000 to 8080

# Option 2: Stop conflicting service
sudo systemctl stop nginx  # If nginx is using port 80

# Option 3: Kill process using port
sudo kill -9 $(lsof -ti:3000)
```

### Out of Disk Space

```bash
# Remove unused images and containers
docker system prune -a

# Remove volumes (WARNING: deletes data)
docker volume prune

# Check disk usage
docker system df
```

### Celery Worker Not Processing Tasks

```bash
# Check worker is running
docker-compose ps celery-worker

# View worker logs
docker-compose logs -f celery-worker

# Restart worker
docker-compose restart celery-worker

# Check Redis connection
docker-compose exec celery-worker redis-cli -h redis ping
```

## 🔐 Security

### Production Checklist

- [ ] Change default admin password
- [ ] Use strong SECRET_KEY
- [ ] Enable HTTPS with SSL certificates
- [ ] Configure proper CORS origins
- [ ] Use Docker secrets for sensitive data
- [ ] Enable MongoDB authentication
- [ ] Restrict network access with firewall
- [ ] Regular security updates
- [ ] Enable Docker Content Trust
- [ ] Use non-root users in containers

### Enable MongoDB Authentication

1. **Update docker-compose.yml**:
```yaml
mongodb:
  environment:
    MONGO_INITDB_ROOT_USERNAME: admin
    MONGO_INITDB_ROOT_PASSWORD: secure-password
```

2. **Update backend connection string**:
```yaml
backend:
  environment:
    MONGO_URL: mongodb://admin:secure-password@mongodb:27017
```

## 📈 Performance Tuning

### Resource Limits

Edit `docker-compose.yml`:

```yaml
backend:
  deploy:
    resources:
      limits:
        cpus: '2'
        memory: 2G
      reservations:
        cpus: '1'
        memory: 1G
```

### Scale Services

```bash
# Scale celery workers
docker-compose up -d --scale celery-worker=3

# View scaled services
docker-compose ps
```

### Optimize Images

```bash
# Use multi-stage builds (already implemented)
# Remove development dependencies
# Minimize layer count
# Use alpine base images where possible
```

## 💾 Data Management

### Backup Data

```bash
# Backup MongoDB
docker-compose exec mongodb mongodump --out /backup
docker cp grype-mongodb:/backup ./mongodb-backup

# Backup scan data
docker cp grype-backend:/data ./scan-data-backup

# Backup volumes
docker run --rm -v grype_mongodb_data:/data -v $(pwd):/backup \
  alpine tar czf /backup/mongodb-backup.tar.gz /data
```

### Restore Data

```bash
# Restore MongoDB
docker cp ./mongodb-backup grype-mongodb:/backup
docker-compose exec mongodb mongorestore /backup

# Restore scan data
docker cp ./scan-data-backup/. grype-backend:/data/
```

### Persist Data

All data is stored in Docker volumes:
- `mongodb_data`: Database files
- `scan_data`: Scan results and work files
- `elasticsearch_data`: Analytics data (optional)

## 🔄 Updates & Upgrades

### Update Application

```bash
# Pull latest changes
git pull origin main

# Rebuild and restart
docker-compose build
docker-compose up -d

# Check logs for issues
docker-compose logs -f
```

### Update Base Images

```bash
# Pull latest base images
docker-compose pull

# Rebuild with new base images
docker-compose build --pull
docker-compose up -d
```

## 🧪 Testing

### Run Tests in Containers

```bash
# Backend tests
docker-compose exec backend pytest

# Frontend tests
docker-compose exec frontend yarn test

# Integration tests
docker-compose exec backend pytest tests/integration/
```

### Health Checks

```bash
# Check all service health
docker-compose ps

# Test backend API
curl http://localhost:8001/api/health

# Test frontend
curl http://localhost:3000/health
```

## 📝 Common Commands Cheat Sheet

```bash
# Start everything
docker-compose up -d

# Stop everything
docker-compose stop

# View logs
docker-compose logs -f [service]

# Restart a service
docker-compose restart [service]

# Rebuild a service
docker-compose build [service]
docker-compose up -d [service]

# Remove everything
docker-compose down -v

# Scale workers
docker-compose up -d --scale celery-worker=3

# Execute commands
docker-compose exec [service] [command]

# View stats
docker stats

# Clean up
docker system prune -a
```

## 🌐 Access Points

Once running, access:

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8001
- **API Docs**: http://localhost:8001/docs
- **MongoDB**: localhost:27017
- **Redis**: localhost:6379
- **Elasticsearch**: http://localhost:9200 (optional)
- **Kibana**: http://localhost:5601 (optional)

## 🎯 Default Credentials

```
Username: admin
Password: changeme
```

**⚠️ Change these immediately in production!**

## 💡 Tips & Best Practices

1. **Use named volumes** for important data
2. **Enable health checks** for all services
3. **Set resource limits** to prevent OOM
4. **Use .dockerignore** to reduce image size
5. **Multi-stage builds** for smaller images
6. **Log to stdout/stderr** for Docker logging
7. **Use environment variables** for configuration
8. **Regular backups** of data volumes
9. **Monitor resource usage** with `docker stats`
10. **Keep images updated** for security patches

## 🆘 Getting Help

### View Service Configuration

```bash
docker-compose config
```

### Inspect Container

```bash
docker inspect grype-backend
docker inspect grype-mongodb
```

### Network Troubleshooting

```bash
# List networks
docker network ls

# Inspect network
docker network inspect grype-network

# Test connectivity
docker-compose exec backend ping mongodb
docker-compose exec frontend ping backend
```

## 📚 Additional Resources

- [Docker Documentation](https://docs.docker.com)
- [Docker Compose Documentation](https://docs.docker.com/compose/)
- [FastAPI with Docker](https://fastapi.tiangolo.com/deployment/docker/)
- [React in Docker](https://mherman.org/blog/dockerizing-a-react-app/)

---

**Ready to deploy!** Run `./docker-start.sh` and access http://localhost:3000 🚀
