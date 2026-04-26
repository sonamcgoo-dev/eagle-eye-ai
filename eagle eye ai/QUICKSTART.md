# AI DVR - Quick Setup

## First Time Setup

### 1. Install Python Dependencies

Open PowerShell or Command Prompt:

```powershell
cd "C:\Users\lord ones\AppData\Local\Programs\Microsoft VS Code\ai-dvr\backend"
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**This will install:**
- OpenCV (video processing)
- EasyOCR (license plate recognition)
- face_recognition (face detection)
- CustomTkinter (desktop GUI)
- Twilio (SMS alerts)

**Note:** Installation takes 5-10 minutes. The `dlib` package compiles from source.

### 2. Create Environment File

Copy the example:

```powershell
copy .env.example .env
```

Edit `.env` with your settings:

```env
# Email (required for alerts)
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
EMAIL_FROM=your-email@gmail.com
EMAIL_TO=recipient@email.com
ENABLE_EMAIL_ALERTS=true

# SMS (optional, for escalation)
TWILIO_ACCOUNT_SID=
TWILIO_AUTH_TOKEN=
TWILIO_PHONE=
ESCALATION_PHONE=
ENABLE_SMS_ESCALATION=false
ESCALATION_THRESHOLD_MINUTES=30

# Storage
STORAGE_PATH=./storage
MAX_STORAGE_GB=50
VIDEO_RETENTION_DAYS=7
ENABLE_CIRCULAR_RECORDING=true

# Detection
ENABLE_LICENSE_PLATE=true
LICENSE_PLATE_CONFIDENCE=0.7
```

### 3. Run the Application

```powershell
python -m app.desktop_app
```

Or double-click `run.bat`

## Gmail App Password Setup

For email alerts to work with Gmail:

1. Go to https://myaccount.google.com/security
2. Enable **2-Step Verification**
3. Go to **App passwords**
4. Create new app password for "Mail"
5. Copy the 16-character password
6. Use this in `.env` file (not your regular password)

## Twilio SMS Setup (Optional)

1. Sign up at https://twilio.com
2. Get free trial phone number
3. Copy Account SID and Auth Token from console
4. Add to `.env` file

## Usage

### Adding Your First Camera

1. Launch the app
2. Go to **Settings** tab
3. Click **+ Add Camera**
4. For webcam: enter `0` as source
5. For IP camera: enter RTSP URL
6. Enable detection options
7. Save settings

### Testing Email Alerts

1. Go to **Settings > Email Alerts**
2. Configure SMTP settings
3. Click **Test Email**
4. Check recipient inbox

## Troubleshooting

### "No module named 'customtkinter'"
Run: `pip install -r requirements.txt`

### "Failed to initialize EasyOCR"
EasyOCR requires additional dependencies. Reinstall:
```
pip uninstall easyocr
pip install easyocr==1.7.0
```

### Camera not showing
- Webcam: Try different indices (0, 1, 2)
- IP Camera: Verify RTSP URL works in VLC player

## Next Steps

1. Configure email alerts
2. Add your cameras
3. Adjust detection sensitivity
4. Test with motion/face/plate detection
5. Set up SMS escalation (optional)

---

For more help, see the full README.md
