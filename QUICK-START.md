# 🚀 Quick Start Guide - Grype Scanner

Get up and running in 5 minutes!

## ⚡ Super Quick Start (Docker)

```bash
# 1. Start everything
./docker-start.sh

# 2. Open browser
# Visit: http://localhost:3000

# 3. Login
# Username: admin
# Password: changeme

# 4. Create your first scan!
```

That's it! 🎉

## 🐳 Docker Deployment (Recommended)

### Prerequisites

- Docker 20.10+
- Docker Compose 2.0+

### Steps

1. **Start Services**
```bash
./docker-start.sh
```

2. **Wait for Services** (30-60 seconds)
```bash
# Check status
docker-compose ps

# All services should show "healthy" or "running"
```

3. **Access Application**
- Frontend: http://localhost:3000
- API Docs: http://localhost:8001/docs
- Kibana: http://localhost:5601 (optional)

4. **Login**
```
Username: admin
Password: changeme
```

5. **Create Your First Scan**
- Click "New Scan"
- Enter scan name (e.g., `test_scan`)
- Add target host with SSH credentials
- Click "Start Scan"

### Common Docker Commands

```bash
# View logs
./docker-logs.sh

# Stop services
./docker-stop.sh

# Restart services
./docker-restart.sh

# Clean everything
./docker-clean.sh
```

## 💻 Native Deployment (Current Setup)

### Prerequisites

- Python 3.11+
- Node.js 18+
- MongoDB running
- Yarn package manager

### Steps

1. **Check Services**
```bash
sudo supervisorctl status
```

2. **Start/Restart Services**
```bash
# Restart backend
sudo supervisorctl restart backend

# Restart frontend
sudo supervisorctl restart frontend

# Restart all
sudo supervisorctl restart all
```

3. **Verify Services**
```bash
# Check backend
curl http://localhost:8001/api/health

# Check frontend
curl http://localhost:3000
```

4. **Access Application**
- Your deployed URL (or http://localhost:3000)

5. **Login**
```
Username: admin
Password: changeme
```

## 🎯 First Scan Workflow

### 1. Login to Dashboard

![Dashboard showing stats and recent scans]

- View total scans
- See active scans
- Check vulnerability counts
- Browse recent scans

### 2. Create New Scan

Click **"New Scan"** and fill in:

```yaml
Scan Prefix: prod_scan_2024

Target 1:
  Host: 192.168.1.100
  Username: root
  Password: your-ssh-password
  Sudo Password: (optional)

# Add more targets with "Add Target" button
```

Click **"Start Scan"**

### 3. Monitor Scan Progress

You'll see:
- **Live logs** streaming in real-time
- **Severity chart** updating as vulnerabilities are found
- **Per-host results** showing scan status
- **Progress indicators** for each target

### 4. Review Results

Once complete:
- **Vulnerability table** with all findings
- **Filter by severity** (Critical, High, Medium, Low)
- **Search** for specific packages or CVEs
- **Export** results as CSV
- **Per-host breakdown** of vulnerabilities

### 5. Analyze & Remediate

For each vulnerability:
- **Package name** and current version
- **Severity level** with color coding
- **CVE identifier** for reference
- **Fix version** if available
- **Publication date** for context

## 🛠️ Configuration

### Change Admin Password

#### Docker:
```bash
# Edit .env.docker
ADMIN_PASSWORD=your-new-password

# Restart backend
docker-compose restart backend
```

#### Native:
```bash
# Edit /app/backend/.env
ADMIN_PASSWORD=your-new-password

# Restart backend
sudo supervisorctl restart backend
```

### Change Backend URL

#### Docker:
```bash
# Edit .env.docker
REACT_APP_BACKEND_URL=https://your-api-domain.com

# Rebuild frontend
docker-compose build frontend
docker-compose up -d frontend
```

#### Native:
```bash
# Edit /app/frontend/.env
REACT_APP_BACKEND_URL=https://your-api-domain.com

# Restart frontend
sudo supervisorctl restart frontend
```

## 🔍 Troubleshooting

### Can't Login?

```bash
# Docker
docker-compose logs backend | grep "Created admin user"

# Native
tail -f /var/log/supervisor/backend.out.log | grep admin
```

### Backend Not Responding?

```bash
# Docker
docker-compose ps backend
docker-compose logs backend

# Native
curl http://localhost:8001/api/health
tail -f /var/log/supervisor/backend.err.log
```

### Frontend Not Loading?

```bash
# Docker
docker-compose ps frontend
docker-compose logs frontend

# Native
curl http://localhost:3000
tail -f /var/log/supervisor/frontend.out.log
```

### MongoDB Issues?

```bash
# Docker
docker-compose ps mongodb
docker-compose exec mongodb mongosh --eval "db.adminCommand('ping')"

# Native
ps aux | grep mongod
mongo --eval "db.adminCommand('ping')"
```

## 📊 Understanding the Dashboard

### Stats Cards

- **Total Scans**: All scans completed
- **Active Scans**: Currently running
- **Critical**: Critical severity vulnerabilities
- **High**: High severity vulnerabilities

### Charts

- **Severity Distribution**: Pie chart showing breakdown
- **Recent Scans**: Last 10 scans with quick access

### Severity Levels

- 🔴 **Critical**: Immediate action required
- 🟠 **High**: Address soon
- 🟡 **Medium**: Schedule remediation
- 🟢 **Low**: Monitor
- 🔵 **Negligible**: Informational

## 🎨 UI Features

### Navigation

- **Dashboard**: Overview and stats
- **New Scan**: Create scan jobs
- **Users**: Manage users (admin only)
- **Settings**: Customize theme

### Real-time Updates

- Logs update every 2 seconds
- Charts refresh automatically
- Status badges update live
- No page refresh needed

### Filtering & Search

- Filter vulnerabilities by severity
- Search for specific packages
- Sort by any column
- Export filtered results

## 💡 Tips & Tricks

1. **Scan Multiple Hosts**: Add multiple targets in one scan for parallel scanning
2. **Monitor Progress**: Watch live logs to track scan progress
3. **Filter Results**: Use severity filter to focus on critical issues
4. **Export Data**: Download CSV for offline analysis
5. **Customize Theme**: Change background colors in Settings
6. **Manage Users**: Create read-only users for team members
7. **Check API Docs**: Visit `/docs` for interactive API documentation
8. **Use Keyboard**: Navigate quickly with tab and enter keys
9. **Bookmark Tasks**: Direct links to scan results for sharing
10. **Regular Scans**: Schedule scans to track vulnerability trends

## 🆘 Getting Help

### Check Logs

```bash
# Docker - All services
./docker-logs.sh

# Docker - Specific service
./docker-logs.sh backend

# Native - Backend
tail -f /var/log/supervisor/backend.out.log

# Native - Frontend
tail -f /var/log/supervisor/frontend.out.log
```

### Health Checks

```bash
# Backend API
curl http://localhost:8001/api/health

# Frontend
curl http://localhost:3000/health

# MongoDB (Docker)
docker-compose exec mongodb mongosh --eval "db.adminCommand('ping')"
```

### Service Status

```bash
# Docker
docker-compose ps

# Native
sudo supervisorctl status
```

### Restart Everything

```bash
# Docker
./docker-restart.sh

# Native
sudo supervisorctl restart all
```

## 📚 Next Steps

1. ✅ Complete your first scan
2. 📊 Review the vulnerability dashboard
3. 👥 Add team members (if admin)
4. 🎨 Customize the theme to your preference
5. 📖 Read the full documentation in README.md
6. 🐳 Review Docker deployment guide (DOCKER-DEPLOYMENT.md)
7. 🔐 Change default credentials
8. 🔄 Set up regular scanning schedule

## 🎉 You're Ready!

Start scanning and securing your infrastructure! 🛡️

---

**Need more help?**
- Full documentation: [README.md](README.md)
- Docker guide: [DOCKER-DEPLOYMENT.md](DOCKER-DEPLOYMENT.md)
- API reference: http://localhost:8001/docs
