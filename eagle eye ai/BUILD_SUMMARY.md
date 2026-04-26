# BUILD SUMMARY - AI DVR Desktop Application

## What Was Built

A **simple, focused Windows desktop application** for license plate and face recognition with email/SMS alerts.

---

## ✅ Completed Features

### 1. License Plate Recognition (ALPR)
- EasyOCR integration for plate detection
- Plate text extraction and validation
- Repeat match tracking (tracks when same plate returns)
- Confidence scoring
- Timestamp logging for each sighting

### 2. Face Recognition
- Dlib-based face detection
- Known face database
- Unknown face alerting
- Repeat detection tracking

### 3. Email Alerts
- SMTP integration (Gmail, Outlook, etc.)
- Snapshot attached to email
- Timestamp and camera info included
- Test email function
- Configurable recipients

### 4. SMS Escalation (Twilio)
- Sends SMS if threat persists
- Configurable threshold (e.g., 30 minutes)
- Escalates to your phone
- Only for persistent threats

### 5. Circular Recording
- Auto-overwrite oldest footage
- Configurable retention (default 7 days)
- Max storage limit
- No manual deletion needed

### 6. Desktop GUI (Native Windows App)
- Modern dark theme UI
- CustomTkinter framework
- No browser required
- Dashboard with stats
- Live camera view
- Recordings browser
- Settings panel

### 7. Quick Wins Included
- Simple one-click setup
- Email export button
- Test email function
- Auto-delete old recordings
- Clear status indicators
- System tray ready

---

## 📁 Project Structure

```
ai-dvr/
├── run.bat                     # Quick launcher
├── README.md                   # User documentation
├── QUICKSTART.md              # Setup guide
├── backend/
│   ├── __main__.py            # Entry point
│   ├── requirements.txt       # Python dependencies
│   ├── .env.example          # Configuration template
│   └── app/
│       ├── desktop_app.py     # Main GUI application
│       ├── core/
│       │   └── config.py      # Settings
│       ├── models/
│       │   └── database.py    # SQLite models
│       ├── services/
│       │   ├── plate_service.py    # License plate recognition
│       │   ├── alert_service.py    # Email/SMS alerts
│       │   ├── ai_service.py       # Face/object detection
│       │   └── video_service.py    # Camera capture
│       └── gui/
│           ├── components.py   # Reusable UI components
│           └── pages.py        # Dashboard, Live, Recordings, Settings
```

---

## 🚀 How to Run

### First Time Setup

```powershell
# 1. Install dependencies
cd "C:\Users\lord ones\AppData\Local\Programs\Microsoft VS Code\ai-dvr\backend"
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 2. Create config
copy .env.example .env

# 3. Edit .env with your email/SMS settings

# 4. Run app
python -m app.desktop_app
```

### Quick Launch (After Setup)

Double-click: `run.bat`

---

## 📧 Email Configuration (Gmail)

1. Go to Google Account → Security
2. Enable 2-Step Verification
3. Create App Password for "Mail"
4. Use the 16-character password in `.env`

```env
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=abcd efgh ijkl mnop  # App password (no spaces)
EMAIL_TO=recipient@email.com
ENABLE_EMAIL_ALERTS=true
```

---

## 📱 SMS Configuration (Twilio - Optional)

1. Sign up at https://twilio.com (free trial)
2. Get phone number
3. Copy Account SID and Auth Token
4. Add to `.env`:

```env
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_token
TWILIO_PHONE=+1234567890
ESCALATION_PHONE=+0987654321
ENABLE_SMS_ESCALATION=true
ESCALATION_THRESHOLD_MINUTES=30
```

---

## 🎯 How It Works

### Detection Flow

1. **Camera captures video** (webcam or IP camera)
2. **AI processes each frame**:
   - Looks for license plates
   - Looks for faces
   - Detects motion
3. **On detection**:
   - Save snapshot
   - Log to database
   - Check if repeat match
   - Send email alert
4. **If threat persists** (30+ min):
   - Send SMS escalation

### Alert Flow

```
Detection → Email with snapshot
   ↓
Still present after 30 min?
   ↓ Yes
SMS to your phone
```

### Storage Flow

```
Record → Save 15-min segments
   ↓
7 days old? → Auto-delete
   ↓
Disk 90% full? → Overwrite oldest
```

---

## ⚙️ Configuration Options

### In `.env` file:

| Setting | Default | Description |
|---------|---------|-------------|
| `MAX_STORAGE_GB` | 50 | Max disk space to use |
| `VIDEO_RETENTION_DAYS` | 7 | Days before auto-delete |
| `ENABLE_CIRCULAR_RECORDING` | true | Auto-overwrite old |
| `LICENSE_PLATE_CONFIDENCE` | 0.7 | Plate detection threshold |
| `REPEAT_MATCH_WINDOW` | 60 | Minutes to track repeats |
| `ESCALATION_THRESHOLD_MINUTES` | 30 | Min before SMS sent |

---

## 🖥️ Desktop App Pages

### Dashboard
- System stats overview
- Active cameras count
- Events today
- Storage usage
- Recent events list

### Live View
- Grid of camera feeds
- Real-time status
- Camera controls

### Recordings
- List of all recordings
- Filter by date/camera
- Export to email button
- Delete old button

### Settings
- Add/remove cameras
- Configure email (SMTP)
- Configure SMS (Twilio)
- Detection toggles
- Storage settings

---

## 🔒 Compliance Features

✅ Local storage only (no cloud)  
✅ Auto-deletion after retention period  
✅ Recording notice displayed  
✅ Email export for evidence  
✅ Audit trail (timestamps, events)  

---

## 📋 What's NOT Included (As Requested)

❌ No web UI  
❌ No mobile apps  
❌ No cloud storage  
❌ No complex analytics  
❌ No heat maps  
❌ No behavior analysis  
❌ No smart home integration  
❌ No user management  

---

## 🛠️ Dependencies

**Core:**
- `customtkinter` - Desktop GUI
- `opencv-python` - Video processing
- `easyocr` - License plate recognition
- `face_recognition` - Face detection
- `ultralytics` - Object detection (YOLO)

**Alerts:**
- `smtplib` (built-in) - Email sending
- `twilio` - SMS escalation

**Database:**
- `sqlite` (built-in) - Local database
- `sqlalchemy` - ORM

---

## 📝 Next Steps

1. **Install dependencies** (5-10 min)
2. **Configure email** in `.env`
3. **Test email** from Settings page
4. **Add your cameras**
5. **Adjust detection sensitivity**
6. **(Optional) Set up Twilio SMS**

---

## 🆘 Support

**Logs:** Check `backend/logs/` folder  
**Database:** `backend/ai_dvr.db`  
**Recordings:** `backend/storage/recordings/`  
**Snapshots:** `backend/storage/snapshots/`  

---

**Total Development Time:** Focused build with only essential features  
**Complexity:** Minimal - just what you need  
**Maintenance:** Low - automatic deletion, circular recording  

---

Ready to use! 🎉
