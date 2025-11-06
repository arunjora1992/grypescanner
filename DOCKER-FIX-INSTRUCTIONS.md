# 🔧 Complete Docker Fix Instructions

## Files to Modify

### 1. frontend/Dockerfile

**Line 2 - Change Node version:**
```dockerfile
# OLD:
FROM node:18-alpine AS build

# NEW:
FROM node:20-alpine AS build
```

**Lines 7-11 - Fix yarn.lock copy:**
```dockerfile
# OLD:
# Copy package files
COPY package.json yarn.lock ./

# Install dependencies
RUN yarn install --frozen-lockfile

# NEW:
# Copy package files
COPY package.json ./
COPY yarn.lock* ./

# Install dependencies
RUN yarn install
```

### 2. backend/worker.py

**This file has been completely rewritten. Replace the entire file with the new version.**

The new worker.py:
- Uses MongoDB instead of SQLite
- Imports from `config` instead of `config.settings`
- Uses async MongoDB client (pymongo)
- Removes dependency on `models.py` and `ingest.py`

**Location**: `/app/backend/worker.py` (already updated in your current setup)

### 3. backend/requirements.txt

**No changes needed** - Already correct with:
- motor==3.6.0 (includes pymongo)
- All other dependencies

## Complete File: frontend/Dockerfile

```dockerfile
# Build stage
FROM node:20-alpine AS build

WORKDIR /app

# Copy package files
COPY package.json ./
COPY yarn.lock* ./

# Install dependencies
RUN yarn install

# Copy source code
COPY . .

# Set backend URL for build (can be overridden)
ARG REACT_APP_BACKEND_URL=http://localhost:8001
ENV REACT_APP_BACKEND_URL=$REACT_APP_BACKEND_URL

# Build the application
RUN yarn build

# Production stage
FROM nginx:alpine

# Copy built assets from build stage
COPY --from=build /app/build /usr/share/nginx/html

# Copy custom nginx configuration
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Expose port
EXPOSE 80

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=10s --retries=3 \
  CMD wget --no-verbose --tries=1 --spider http://localhost:80 || exit 1

# Start nginx
CMD ["nginx", "-g", "daemon off;"]
```

## Build Commands

After making these changes:

```bash
# Clean build (recommended)
docker-compose build --no-cache

# Or build specific services
docker-compose build --no-cache frontend
docker-compose build --no-cache backend

# Start services
docker-compose up -d

# Check logs
docker-compose logs -f
```

## Verification

```bash
# Check all services are running
docker-compose ps

# All should show "Up" or "healthy"

# Test backend
curl http://localhost:8001/api/health

# Test frontend
curl http://localhost:3000

# Check worker logs
docker-compose logs celery-worker
```

## Summary of Changes

| File | Change | Reason |
|------|--------|--------|
| `frontend/Dockerfile` | Node 18 → 20 | react-router-dom@7 requires Node 20+ |
| `frontend/Dockerfile` | yarn.lock copy | Make optional with wildcard |
| `frontend/Dockerfile` | Remove --frozen-lockfile | Allow yarn to generate lockfile if missing |
| `backend/worker.py` | Complete rewrite | MongoDB support, new config structure |
| `backend/requirements.txt` | No change | Already correct |

## Troubleshooting

### If frontend still fails:
```bash
# Ensure yarn.lock exists
cd frontend
ls -la yarn.lock

# If missing, generate it:
yarn install
```

### If backend/worker fails:
```bash
# Check MongoDB connection
docker-compose exec backend python -c "from pymongo import MongoClient; print(MongoClient('mongodb://mongodb:27017').admin.command('ping'))"

# Check worker logs
docker-compose logs -f celery-worker
```

### Port conflicts:
```bash
# Edit docker-compose.yml and change ports:
# Frontend: "3000:80" → "8080:80"
# Backend: "8001:8001" → "8002:8001"
```

## Success Indicators

✅ All 7 services running
✅ Frontend accessible at http://localhost:3000
✅ Backend API at http://localhost:8001/api/health
✅ Can login with admin/changeme
✅ Can create and view scans

