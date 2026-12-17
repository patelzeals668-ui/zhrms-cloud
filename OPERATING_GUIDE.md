# Operating Guide - Frappe HRMS Local Development

**Repository:** D:\PROJECTS\HRMS\hrms  
**Last Updated:** 2026-12-16  
**Status:** Docker blocked (WSL issue) - Local bench alternative documented

---

## Quick Start Options

### Option 1: Docker (Preferred - Currently Blocked)
```powershell
# Prerequisites: Docker Desktop with WSL 2 working
cd D:\PROJECTS\HRMS\hrms\docker
docker-compose up -d

# Wait 5-10 minutes for full initialization
# Check logs: docker-compose logs -f frappe

# Access: http://localhost:8000 or http://hrms.localhost:8000
# Default Login: Administrator / admin
```

### Option 2: Local Bench (Alternative - Requires Setup)
```powershell
# Prerequisites:
# - Python 3.10+
# - Node.js 18+
# - Redis (Windows: memurai or WSL Redis)
# - MariaDB/MySQL
# - Git

# 1. Install frappe-bench
pip install frappe-bench

# 2. Initialize bench
bench init frappe-bench --skip-redis-config-generation --verbose
cd frappe-bench

# 3. Get required apps
bench get-app erpnext --branch version-17
bench get-app hrms --branch version-17
bench get-app D:\PROJECTS\HRMS\hrms\smart_attendance  # Local path

# 4. Create site
bench new-site hrms.localhost
# Enter MySQL root password, set Administrator password

# 5. Install apps
bench --site hrms.localhost install-app erpnext
bench --site hrms.localhost install-app hrms
bench --site hrms.localhost install-app smart_attendance

# 6. Configure Smart Attendance
bench --site hrms.localhost set-config smart_attendance_capture_photo 1
bench --site hrms.localhost set-config smart_attendance_require_photo 1
bench --site hrms.localhost set-config smart_attendance_max_accuracy_m 100

# 7. Add to hosts file (requires Administrator)
bench --site hrms.localhost add-to-hosts
# Or manually add to C:\Windows\System32\drivers\etc\hosts:
# 127.0.0.1    hrms.localhost

# 8. Start development server
bench start
# Access: http://hrms.localhost:8000
```

### Option 3: Frappe Cloud (Production/Managed)
- Visit: https://frappecloud.com/hrms/signup
- One-click HRMS deployment
- Handles infrastructure, backups, SSL, updates

---

## Verified Startup Commands

### Docker (when working)
```powershell
# Start
cd D:\PROJECTS\HRMS\hrms\docker
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f frappe

# Stop (preserves data)
docker-compose down

# Stop and remove data volumes
docker-compose down -v

# Restart
docker-compose restart
```

### Local Bench
```powershell
# From bench directory (e.g., D:\PROJECTS\HRMS\hrms\frappe-bench)
bench start                    # Start all services (web, socketio, schedule, worker)
bench start --no-watch         # Start without file watching
bench --site hrms.localhost console  # Python console for site
bench --site hrms.localhost backup   # Backup database and files
bench --site hrms.localhost migrate  # Run migrations
bench build --app hrms         # Build frontend assets
bench build                    # Build all apps
bench clear-cache              # Clear all caches
bench restart                  # Restart all services
bench stop                     # Stop all services
```

---

## Verified Shutdown Commands

### Docker
```powershell
cd D:\PROJECTS\HRMS\hrms\docker

# Graceful shutdown (preserves database)
docker-compose down

# Force stop
docker-compose kill

# Complete cleanup (removes database!)
docker-compose down -v
```

### Local Bench
```powershell
# In bench directory
bench stop          # Graceful stop
# Or Ctrl+C in bench start terminal

# Force stop if needed
taskkill /f /im python.exe
taskkill /f /im node.exe
```

---

## Daily Development Workflow

### 1. Start Environment
```powershell
# Docker
cd D:\PROJECTS\HRMS\hrms\docker
docker-compose up -d

# Local bench
cd D:\PROJECTS\HRMS\hrms\frappe-bench
bench start
```

### 2. Access Site
- **URL:** http://hrms.localhost:8000 (or http://localhost:8000 for Docker)
- **Login:** Administrator / (password set during setup)

### 3. Make Code Changes
- Edit Python files in `hrms/` - auto-reload on save
- Edit Vue/JS files in `frontend/`, `islands/`, `roster/` - Vite HMR
- Run `bench build --app hrms` for production builds

### 4. Run Tests
```powershell
# In bench directory
bench run-tests --app hrms                    # All HRMS tests
bench run-tests --app hrms --test hrms.tests.test_setup_wizard  # Specific test
bench run-tests --app frappe --test frappe.tests.test_doctype  # Frappe tests
```

### 5. Database Operations
```powershell
# Backup
bench --site hrms.localhost backup --with-files

# Restore (from backup file)
bench --site hrms.localhost restore path/to/backup.sql.gz

# Migrate (after code updates)
bench --site hrms.localhost migrate

# Shell access
bench --site hrms.localhost console
# Then: import frappe; frappe.get_doc(...)
```

### 6. Seed Demo Data
```powershell
# In bench console (as Administrator)
exec(open("D:/PROJECTS/HRMS/hrms/ZAUTOMATION_DEMO_SEED.py", encoding="utf-8").read())

# Or via bench execute
bench --site hrms.localhost execute "exec(open('D:/PROJECTS/HRMS/hrms/ZAUTOMATION_DEMO_SEED.py', encoding='utf-8').read())"
```

---

## Configuration Reference

### Site Config (sites/hrms.localhost/site_config.json)
```json
{
  "db_name": "_48deb31af85bb4eb",
  "db_password": "your-password",
  "redis_cache": "redis://localhost:11000",
  "redis_queue": "redis://localhost:11000",
  "redis_socketio": "redis://localhost:11000",
  "socketio_port": 9000,
  "developer_mode": 1,
  "smart_attendance_capture_photo": 1,
  "smart_attendance_require_photo": 1,
  "smart_attendance_max_accuracy_m": 100,
  "smart_attendance_demo_location_name": "Authorized Test Office",
  "smart_attendance_demo_latitude": 12.9716,
  "smart_attendance_demo_longitude": 77.5946,
  "smart_attendance_demo_radius_m": 100
}
```

### HR Settings (via Desk > HR Settings)
| Setting | Recommended Value |
|---------|------------------|
| Allow Geolocation Tracking | ✅ Enabled |
| Allow Employee Checkin from Mobile App | ✅ Enabled |
| Employee Naming | Naming Series |
| Leave Approver Mandatory | ✅ Enabled |
| Expense Approver Mandatory | ✅ Enabled |
| Retirement Age | 60 |

### Smart Attendance Config
```powershell
# Enable photo capture
bench --site hrms.localhost set-config smart_attendance_capture_photo 1

# Require photo for check-in
bench --site hrms.localhost set-config smart_attendance_require_photo 1

# Max GPS accuracy (meters)
bench --site hrms.localhost set-config smart_attendance_max_accuracy_m 100

# Demo location (for seed script)
bench --site hrms.localhost set-config smart_attendance_demo_location_name "Authorized Test Office"
bench --site hrms.localhost set-config smart_attendance_demo_latitude 12.9716
bench --site hrms.localhost set-config smart_attendance_demo_longitude 77.5946
bench --site hrms.localhost set-config smart_attendance_demo_radius_m 100

# Apply demo data
bench --site hrms.localhost execute smart_attendance.demo_data.reconfigure_demo_attendance_from_site_config
```

---

## Troubleshooting

### Docker Issues

**WSL Update Required Error:**
```
Error: Docker Desktop is unable to start - WSL update required
```
**Solutions:**
1. Run Windows Update, check for WSL kernel updates
2. Run `wsl --update` in PowerShell (Admin)
3. Run `wsl --shutdown` then restart Docker Desktop
4. Reinstall Docker Desktop with "Use WSL 2" option
5. **Workaround:** Use local bench instead

**Port Already in Use:**
```powershell
# Check what's using port 8000
netstat -ano | findstr :8000
# Kill the process
taskkill /PID <PID> /F
```

**Container Won't Start:**
```powershell
# Check logs
docker-compose logs frappe

# Common issues:
# - MariaDB not ready: increase startup delay in init.sh
# - Permission errors: check volume mounts
# - Out of memory: increase Docker Desktop memory limit
```

### Local Bench Issues

**ModuleNotFoundError: frappe**
```powershell
# Ensure you're in bench directory and using bench's python
cd frappe-bench
./env/bin/python -c "import frappe"  # Linux/Mac
.\env\Scripts\python.exe -c "import frappe"  # Windows
```

**Redis Connection Error:**
```powershell
# Start Redis (Windows)
# Option 1: Memurai (Redis-compatible)
memurai.exe

# Option 2: WSL Redis
wsl -d Ubuntu -- redis-server

# Option 3: Docker Redis only
docker run -d -p 6379:6379 redis:alpine
```

**MariaDB Connection Error:**
```powershell
# Check MariaDB service
# Windows: services.msc > MariaDB
# Or start via command line
"C:\Program Files\MariaDB 11.8\bin\mysqld.exe"
```

**Port 8000/9000 Conflicts:**
```powershell
# bench uses 8000 for web, 9000 for socketio
# Change in sites/hrms.localhost/site_config.json:
# "webserver_port": 8001
# "socketio_port": 9001
```

### Common Fixes

**Clear All Caches:**
```powershell
bench clear-cache
bench --site hrms.localhost clear-cache
```

**Reset Frontend Assets:**
```powershell
bench build --app hrms --force
bench build --app frappe --force
```

**Fix Permissions (Linux/WSL):**
```bash
chown -R frappe:frappe /home/frappe/frappe-bench
find /home/frappe/frappe-bench -type f -name "*.pyc" -delete
find /home/frappe/frappe-bench -type d -name "__pycache__" -exec rm -rf {} +
```

**Database Migration Issues:**
```powershell
# Force migrate
bench --site hrms.localhost migrate --skip-failing

# Or manually run patches
bench --site hrms.localhost execute "frappe.db.commit()"
```

---

## Demo Data Management

### Seed Demo Data
```powershell
# Full seed (creates company, employees, shifts, leave, payroll)
bench --site hrms.localhost console
# In console:
exec(open("D:/PROJECTS/HRMS/hrms/ZAUTOMATION_DEMO_SEED.py", encoding="utf-8").read())
```

### Demo Credentials
After seeding, credentials are saved to a git-ignored file:
```powershell
# Location (created by seed script)
./demo_credentials.json  # Relative to bench directory
```

### Clean Demo Data
```powershell
# Backup first!
bench --site hrms.localhost backup --with-files

# Clean specific doctypes (example)
bench --site hrms.localhost execute "
import frappe
for dt in ['Employee', 'Leave Application', 'Attendance', 'Salary Slip']:
    frappe.db.delete(dt, {'company': 'Zautomation'})
frappe.db.commit()
"
```

### Reset Site Completely
```powershell
# Drop and recreate site
bench --site hrms.localhost drop-site --force
bench new-site hrms.localhost
bench --site hrms.localhost install-app erpnext
bench --site hrms.localhost install-app hrms
bench --site hrms.localhost install-app smart_attendance
```

---

## Production Deployment Checklist

**Not Ready for Production - See DEPLOYMENT.md**

### Required Before Production:
- [ ] Pin Frappe, ERPNext, HRMS, Python, MariaDB, Redis versions
- [ ] Validate India Payroll statutory compliance
- [ ] Use immutable production image (not `bench start`)
- [ ] Configure HTTPS with valid certificates
- [ ] Set up protected secrets management
- [ ] Configure durable database/file storage (managed DB, S3)
- [ ] Implement role isolation and private file access
- [ ] Test encrypted backup and isolated restore/rollback
- [ ] Complete security, role, workflow, device, browser testing
- [ ] Do NOT enable facial matching/liveness without safeguards
- [ ] Do NOT enable statutory payroll without validation

---

## Useful Aliases (Add to PowerShell Profile)

```powershell
# Add to $PROFILE (notepad $PROFILE)
function hrms-docker { cd D:\PROJECTS\HRMS\hrms\docker; docker-compose $args }
function hrms-bench { cd D:\PROJECTS\HRMS\hrms\frappe-bench; bench $args }
function hrms-site { bench --site hrms.localhost $args }
function hrms-console { bench --site hrms.localhost console }
function hrms-backup { bench --site hrms.localhost backup --with-files }
function hrms-migrate { bench --site hrms.localhost migrate }
function hrms-build { bench build --app hrms }
function hrms-seed { bench --site hrms.localhost execute "exec(open('D:/PROJECTS/HRMS/hrms/ZAUTOMATION_DEMO_SEED.py', encoding='utf-8').read())" }
function hrms-logs { cd D:\PROJECTS\HRMS\hrms\docker; docker-compose logs -f frappe }
```

---

## File Locations Reference

| Component | Location |
|-----------|----------|
| HRMS App | `D:\PROJECTS\HRMS\hrms\hrms\` |
| Smart Attendance | `D:\PROJECTS\HRMS\hrms\smart_attendance\` |
| Frontend (Employee Portal) | `D:\PROJECTS\HRMS\hrms\frontend\` |
| Islands (React) | `D:\PROJECTS\HRMS\hrms\islands\` |
| Roster (Vue) | `D:\PROJECTS\HRMS\hrms\roster\` |
| Docker Config | `D:\PROJECTS\HRMS\hrms\docker\` |
| Demo Seed Script | `D:\PROJECTS\HRMS\hrms\ZAUTOMATION_DEMO_SEED.py` |
| Bench Directory (local) | `D:\PROJECTS\HRMS\hrms\frappe-bench\` |
| Site Config | `frappe-bench/sites/hrms.localhost/site_config.json` |
| Database Backups | `frappe-bench/sites/hrms.localhost/private/backups/` |
| File Storage | `frappe-bench/sites/hrms.localhost/public/files/`, `private/files/` |

---

## Support Resources

- **Frappe Framework Docs:** https://frappeframework.com/docs
- **HRMS Docs:** https://docs.frappe.io/hr
- **ERPNext Docs:** https://docs.erpnext.com
- **Frappe Cloud:** https://frappecloud.com
- **Community Forum:** https://discuss.erpnext.com
- **GitHub Issues:** https://github.com/frappe/hrms/issues

---

*This guide is for local development only. See DEPLOYMENT.md for production requirements.*