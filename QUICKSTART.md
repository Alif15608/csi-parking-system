# Quick Start Guide - 5 Minutes Setup

Follow these steps to get the Smart Parking Monitoring System running locally.

## Step 1: Backend Setup (Terminal 1)

```bash
# Navigate to backend directory
cd backend

# Install Python dependencies
pip install -r requirements.txt

# Run database migrations
python manage.py migrate

# Seed initial data (4 zones with 200 devices)
python manage.py seed_data

# Start Django server
python manage.py runserver
```

**Expected Output:**
```
Starting development server at http://127.0.0.1:8000/
```

**API will be available at:** `http://localhost:8000/api/`
**Admin panel:** `http://localhost:8000/admin/`

---

## Step 2: Frontend Setup (Terminal 2)

```bash
# Navigate to frontend directory
cd frontend

# Install Node dependencies
npm install

# Start Vite development server
npm run dev
```

**Expected Output:**
```
Local: http://localhost:3000/
```

**Dashboard will be available at:** `http://localhost:3000/`

---

## Step 3: Access the System

1. **Dashboard:** Open browser to `http://localhost:3000/`
2. **API Explorer:** Navigate to `http://localhost:8000/api/`
3. **Admin Panel:** Go to `http://localhost:8000/admin/`

---

## Step 4: Send Test Data (Terminal 3)

```bash
# Send telemetry data
curl -X POST http://localhost:8000/api/telemetry/ \
  -H "Content-Type: application/json" \
  -d '{
    "device_code": "PARK-Basement1-S001",
    "voltage": 220.5,
    "current": 5.2,
    "power_factor": 0.92,
    "timestamp": "2026-02-16T10:30:00Z"
  }'

# Send parking occupancy
curl -X POST http://localhost:8000/api/parking-log/ \
  -H "Content-Type: application/json" \
  -d '{
    "device_code": "PARK-Basement1-S001",
    "is_occupied": true,
    "timestamp": "2026-02-16T10:45:00Z"
  }'
```

---

## Troubleshooting

**Port already in use?**
```bash
# Change Django port
python manage.py runserver 8001

# Change Frontend port in vite.config.js
# Or use: npm run dev -- --port 3001
```

**Database error?**
```bash
# Reset database
rm backend/db.sqlite3
python manage.py migrate
python manage.py seed_data
```

**Module not found?**
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
npm install
```

---

## System Architecture Overview

```
User Browser
     ↓
React Frontend (http://localhost:3000)
     ↓
Django API (http://localhost:8000/api)
     ↓
SQLite Database (backend/db.sqlite3)
```

---

## Default Data

The seed script creates:
- **1 Facility:** Downtown Parking Complex
- **4 Zones:** Basement-1, Basement-2, Outdoor, VIP
- **200 Devices:** Distributed across zones
- **Targets:** Daily usage targets per zone

---

## Key Endpoints to Test

```bash
# Get dashboard summary
curl http://localhost:8000/api/dashboard/summary/

# List all devices
curl http://localhost:8000/api/devices/

# Get zone info
curl http://localhost:8000/api/zones/

# List alerts
curl http://localhost:8000/api/alerts/

# Get device status
curl http://localhost:8000/api/dashboard/device_status/
```

---

## Next Steps

1. Review the full README.md for detailed documentation
2. Explore the API endpoints using the DRF browsable API
3. Check the admin panel at http://localhost:8000/admin/
4. Customize device data and thresholds in settings
5. Deploy to production when ready

---

**Questions?** Check the troubleshooting section in README.md

---

Start time: ~5 minutes
Maintenance: Keep both servers running
Database: Auto-persists to backend/db.sqlite3
