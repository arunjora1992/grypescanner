# Grype Scanner - Modern Vulnerability Management Platform

A modern, full-stack vulnerability scanning platform built with **React** and **FastAPI**, featuring a beautiful glassmorphism UI and real-time scanning capabilities powered by Grype.

![Grype Scanner UI](https://img.shields.io/badge/Stack-React%20%2B%20FastAPI-purple?style=for-the-badge)

## 🎨 Features

### Modern React UI
- **Glassmorphism Design** - Beautiful, modern interface with backdrop blur effects
- **Real-time Updates** - Live scan progress and log streaming
- **Interactive Charts** - Vulnerability distribution with Recharts
- **Responsive Layout** - Works seamlessly on desktop and mobile
- **Dark Theme** - Optimized for reduced eye strain

### Core Functionality
- **Vulnerability Scanning** - SSH-based remote host scanning with Grype
- **Multi-target Support** - Scan multiple hosts simultaneously
- **Real-time Monitoring** - Watch scan progress with live logs
- **Severity Analysis** - Detailed breakdown of vulnerabilities by severity
- **User Management** - Role-based access control (Admin/User)
- **Settings Management** - Customizable themes and configurations

## 🚀 Getting Started

### Default Credentials
```
Username: admin
Password: changeme
```

### Access the Application
- **Frontend**: Your deployed URL (e.g., https://grype-scanner-ui.preview.emergentagent.com)
- **Backend API**: Backend URL + /api (e.g., https://your-backend.com/api)
- **API Health**: GET /api/health

## 📋 Workflow

### 1. Login
- Use default credentials to access the dashboard
- First-time login will show the dashboard with stats

### 2. Create a New Scan
- Navigate to **"New Scan"** from the sidebar
- Enter scan prefix (e.g., `prod_scan_2024`)
- Add target hosts with SSH credentials:
  - Host/IP address
  - SSH username
  - SSH password
  - Sudo password (optional, uses SSH password if empty)
- Click **"Start Scan"** to begin

### 3. Monitor Scan Progress
- Automatically redirected to **Task Detail** page
- View **live logs** in real-time
- Watch **severity distribution** chart update
- See per-host results as they complete

### 4. Analyze Results
- Review **vulnerability table** with filtering
- Filter by severity (Critical, High, Medium, Low)
- View package names, versions, and CVEs
- Check fix versions for remediation

### 5. Manage Users (Admin Only)
- Navigate to **"Users"** page
- Add new users with roles (admin/user)
- Delete users as needed

## 🎯 Key Pages

### Dashboard
- **Stats Overview**: Total scans, active scans, vulnerability counts
- **Severity Chart**: Pie chart showing distribution
- **Recent Scans**: Quick access to latest scans

### Task Detail
- **Live Log Viewer**: Real-time scan output
- **Severity Distribution**: Interactive pie chart
- **Per-Host Results**: Status and vulnerability counts
- **Vulnerability Table**: Filterable, sortable list

### New Scan
- **Simple Form**: Easy to configure scans
- **Multi-target Support**: Add multiple hosts
- **Validation**: Ensures all required fields

### Users
- **User List**: All system users
- **Role Management**: Admin and user roles
- **Quick Actions**: Add and delete users

### Settings
- **Theme Customization**: Change background colors
- **Color Presets**: Quick theme selection
- **Kibana Integration**: Optional analytics URL

## 🎨 UI Features

### Design Elements
- **Glassmorphism Effects**: Frosted glass UI components
- **Gradient Buttons**: Purple to pink gradients
- **Status Badges**: Color-coded indicators
- **Smooth Animations**: Fade-in effects
- **Responsive Grid**: Adapts to any screen size

### Color Scheme
- **Background**: Dark gradient (gray-900 to purple-900)
- **Glass Cards**: Semi-transparent with blur
- **Accents**: Purple (#7c3aed) and Pink (#ec4899)
- **Severity Colors**:
  - Critical: Red (#ef4444)
  - High: Orange (#f97316)
  - Medium: Yellow (#eab308)
  - Low: Green (#84cc16)
  - Negligible: Cyan (#06b6d4)

## 📡 API Endpoints

### Authentication
```
POST /api/auth/login      - Login with username/password
POST /api/auth/logout     - Logout current user
GET  /api/auth/me         - Get current user info
```

### Tasks
```
GET  /api/tasks           - List all scans
POST /api/tasks           - Create new scan
GET  /api/tasks/{id}      - Get scan details
GET  /api/tasks/{id}/events  - Get scan logs
GET  /api/tasks/{id}/vulns   - Get vulnerabilities
```

### Users (Admin Only)
```
GET    /api/users         - List all users
POST   /api/users         - Create new user
DELETE /api/users/{username}  - Delete user
```

### Dashboard & Settings
```
GET  /api/stats           - Dashboard statistics
GET  /api/settings        - Get application settings
POST /api/settings        - Update settings
```

## 🔐 Security Features

- **JWT Authentication**: Token-based security
- **Password Hashing**: Bcrypt with salt
- **Role-based Access**: Admin vs User permissions
- **CORS Protection**: Configurable origins
- **Secure Storage**: Environment variables for secrets

## 🛠️ Technical Stack

### Frontend
- **React 19**: Modern hooks and concurrent features
- **Tailwind CSS**: Utility-first styling
- **Recharts**: Interactive chart library
- **React Router**: Client-side routing
- **Axios**: HTTP client
- **React Hot Toast**: Notifications

### Backend
- **FastAPI**: High-performance async API
- **Motor**: Async MongoDB driver
- **Pydantic**: Data validation
- **PyJWT**: JWT token handling
- **Passlib**: Password hashing
- **Uvicorn**: ASGI server

### Database
- **MongoDB**: Document-based storage
- **Collections**: users, tasks, task_events, settings

### Scanner
- **Grype**: Vulnerability scanner
- **SSH**: Remote host access via Paramiko
- **Celery**: Async task queue (ready for use)

## 📊 Database Schema

### Users Collection
```javascript
{
  username: "admin",
  password_hash: "$2b$12$...",
  role: "admin",
  created_at: ISODate("2024-11-06")
}
```

### Tasks Collection
```javascript
{
  id: "1730890123456",
  created_at: ISODate("2024-11-06"),
  created_by: "admin",
  prefix: "prod_scan_2024",
  targets: [
    {
      host: "192.168.1.100",
      username: "root",
      password: "***",
      sudo_password: "***"
    }
  ],
  status: "finished",
  meta: {
    results: [...],
    severity_total: {
      Critical: 5,
      High: 12,
      Medium: 23
    }
  }
}
```

## 🎭 Improvements Over Original

### Original Implementation (Flask)
- Server-side Jinja2 templates
- jQuery for interactivity
- Chart.js for simple charts
- SQLite database
- Basic CSS styling

### New Implementation (React + FastAPI)
✅ **Modern React SPA** with component architecture
✅ **RESTful API** design with FastAPI
✅ **MongoDB** for scalability
✅ **JWT Authentication** for security
✅ **Glassmorphism UI** with Tailwind
✅ **Real-time Updates** with polling
✅ **Interactive Charts** with Recharts
✅ **Better Error Handling** and validation
✅ **Responsive Design** for all devices
✅ **Hot Module Reloading** for development

## 🚦 Service Status

Check if services are running:
```bash
sudo supervisorctl status
```

Expected output:
```
backend    RUNNING   pid xxx
frontend   RUNNING   pid xxx
mongodb    RUNNING   pid xxx
```

Restart services:
```bash
sudo supervisorctl restart backend
sudo supervisorctl restart frontend
```

## 🐛 Troubleshooting

### Can't Login
- Check backend is running: `curl http://localhost:8001/api/health`
- Verify MongoDB is running: `ps aux | grep mongod`
- Check credentials: `admin / changeme`

### Scan Not Starting
- Ensure targets have valid SSH credentials
- Check backend logs: `tail -f /var/log/supervisor/backend.err.log`
- Verify network connectivity to target hosts

### Frontend Not Loading
- Check frontend logs: `tail -f /var/log/supervisor/frontend.out.log`
- Verify backend URL in `/app/frontend/.env`
- Clear browser cache and reload

### API Errors
- Check CORS settings in backend `.env`
- Verify MongoDB connection
- Check JWT token expiration (24 hours default)

## 📝 Configuration Files

### Backend `/app/backend/.env`
```env
MONGO_URL=mongodb://localhost:27017
DB_NAME=grype_scanner
SECRET_KEY=your-secret-key
ADMIN_USER=admin
ADMIN_PASSWORD=changeme
CORS_ORIGINS=*
WORK_DIR=/tmp/grype_work
RETENTION_DAYS=30
```

### Frontend `/app/frontend/.env`
```env
REACT_APP_BACKEND_URL=https://your-backend-url.com
WDS_SOCKET_PORT=443
```

## 🔮 Future Enhancements

- [ ] WebSocket for real-time updates
- [ ] Scheduled/recurring scans
- [ ] Email notifications
- [ ] PDF report generation
- [ ] Elasticsearch analytics
- [ ] Docker container scanning
- [ ] CI/CD pipeline integration
- [ ] Multi-tenancy support
- [ ] Audit logging
- [ ] Advanced filtering and search

## 📚 Project Structure

```
/app/
├── backend/              # FastAPI backend
│   ├── server.py        # Main application
│   ├── config.py        # Configuration
│   ├── database.py      # MongoDB connection
│   ├── auth_utils.py    # JWT authentication
│   ├── schemas.py       # Pydantic models
│   └── requirements.txt
├── frontend/            # React frontend
│   ├── src/
│   │   ├── pages/      # Page components
│   │   ├── components/ # Reusable components
│   │   ├── context/    # React context
│   │   ├── utils/      # Utilities
│   │   ├── App.js
│   │   └── App.css
│   └── package.json
└── grype_webapp_full_v3/ # Original reference
```

## 🎓 Learning Resources

- **React**: https://react.dev
- **FastAPI**: https://fastapi.tiangolo.com
- **Tailwind CSS**: https://tailwindcss.com
- **MongoDB**: https://www.mongodb.com/docs
- **Grype**: https://github.com/anchore/grype

---

**Built with ❤️ using React, FastAPI, MongoDB, and Grype**

Need help? Check the troubleshooting section or review the original implementation in `/app/grype_webapp_full_v3/`
