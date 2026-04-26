# 🦅 AI Eagle Eye - Installation Guide

## Quick Install Options

### Option A: Installer Wizard (Easiest)

**If you have the installer:**
1. Run `AI_Eagle_Eye_Setup_1.0.0.exe`
2. Click **Next** through the wizard
3. Choose startup options
4. Click **Install**
5. Done! Launch from Start Menu

**Don't have the installer? Build it:**

1. Install Inno Setup:
   ```powershell
   winget install JrSoftware.InnoSetup
   ```

2. Build installer:
   ```cmd
   build_installer.bat
   ```

3. Run the created installer in `installer_output\`

---

### Option B: Manual Setup

1. **Run the setup script:**
   ```cmd
   setup.bat
   ```

2. **Wait for installation** (5-10 minutes)

3. **Configure email** in `backend\.env`

4. **Launch:**
   ```cmd
   AI_Eagle_Eye.bat
   ```

---

## Detailed Setup Instructions

### Step 1: Python Installation

AI Eagle Eye requires Python 3.11 or higher.

**Install Python:**
1. Download from: https://python.org/downloads/
2. Run installer
3. ✅ **IMPORTANT:** Check "Add Python to PATH"
4. Click "Install Now"

**Verify installation:**
```cmd
python --version
```
Should show: `Python 3.11.x` or higher

---

### Step 2: Install AI Eagle Eye

#### Using setup.bat (Recommended)

1. Navigate to AI Eagle Eye folder
2. Double-click `setup.bat`
3. Wait for installation to complete

The script will:
- Create virtual environment
- Install all dependencies
- Create configuration file

#### Manual Installation

```cmd
cd backend
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
```

---

### Step 3: Configure Email Alerts

**Why?** AI Eagle Eye sends email alerts with snapshots when detections occur.

**For Gmail:**

1. **Get App Password:**
   - Go to: https://myaccount.google.com/security
   - Enable "2-Step Verification" (if not already)
   - Click "App passwords"
   - Select app: "Mail"
   - Select device: "Other (Custom name)"
   - Enter: "AI Eagle Eye"
   - Click "Generate"
   - Copy the 16-character password

2. **Edit .env file:**
   - Open `backend\.env` in Notepad
   - Update these lines:
   
   ```env
   SMTP_USERNAME=your-email@gmail.com
   SMTP_PASSWORD=abcd efgh ijkl mnop
   EMAIL_FROM=your-email@gmail.com
   EMAIL_TO=recipient@email.com
   ENABLE_EMAIL_ALERTS=true
   ```

3. **Save the file**

---

### Step 4: Configure SMS (Optional)

**Why?** SMS alerts are sent if a threat persists for 30+ minutes.

**Setup Twilio:**

1. **Create Account:**
   - Go to: https://signup.twilio.com/
   - Sign up for free trial
   - Verify phone number

2. **Get Credentials:**
   - From Twilio Console, copy:
     - Account SID (starts with AC)
     - Auth Token
   - Buy a phone number (or use trial number)

3. **Edit .env:**
   ```env
   TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxx
   TWILIO_AUTH_TOKEN=your_token_here
   TWILIO_PHONE=+1234567890
   ESCALATION_PHONE=+0987654321
   ENABLE_SMS_ESCALATION=true
   ESCALATION_THRESHOLD_MINUTES=30
   ```

---

### Step 5: Launch AI Eagle Eye

**Method 1: Double-click**
- Run `AI_Eagle_Eye.bat`

**Method 2: Command line**
```cmd
cd backend
.\venv\Scripts\activate
python -m app.desktop_app
```

---

## Post-Installation Configuration

### Add Your First Camera

1. Launch AI Eagle Eye
2. Click **Settings** tab
3. Click **+ Add Camera**
4. Fill in details:

**For Webcam:**
```
Name: Front Door
Source: 0
Type: webcam
```

**For IP Camera:**
```
Name: Driveway
Source: rtsp://admin:password@192.168.1.100:554/stream
Type: ip_camera
```

5. Enable detections:
   - ✅ Motion Detection
   - ✅ Face Detection  
   - ✅ License Plate Recognition

6. Click **Save Settings**

### Test Email Alerts

1. In **Settings > Email Alerts**
2. Click **Test Email**
3. Check recipient inbox
4. Should receive: "Test email from AI Eagle Eye"

### Adjust Detection Sensitivity

1. In **Settings > Detection**
2. Adjust **Motion Sensitivity** slider:
   - Left (lower number) = More sensitive
   - Right (higher number) = Less sensitive
3. Recommended starting point: 25

---

## Installation Troubleshooting

### "Python not found"

**Cause:** Python not installed or not in PATH

**Fix:**
1. Reinstall Python from python.org
2. ✅ Check "Add Python to PATH" during install
3. Restart computer
4. Try again

### "No module named 'customtkinter'"

**Cause:** Dependencies not installed

**Fix:**
```cmd
cd backend
.\venv\Scripts\activate
pip install -r requirements.txt
```

### "Permission denied" errors

**Cause:** Running without admin rights

**Fix:**
1. Right-click `setup.bat`
2. Select "Run as administrator"

### Installer build fails

**Cause:** Inno Setup not installed

**Fix:**
```powershell
winget install JrSoftware.InnoSetup
```

Then run `build_installer.bat` again

### Email test fails

**Cause:** Wrong Gmail password

**Fix:**
- Must use **App Password**, not regular password
- App Password is 16 characters (spaces don't matter)
- Regular Gmail password won't work

---

## What Gets Installed

### Files Created

```
C:\Program Files\AI Eagle Eye\
├── AI_Eagle_Eye.exe      # Launcher
├── backend\
│   ├── app\              # Application code
│   ├── requirements.txt  # Dependencies
│   └── .env             # Your settings
└── storage\             # Recordings (auto-created)
```

### Registry Entries

- Uninstaller in Control Panel
- File associations (future)
- Startup entry (if selected)

### Shortcuts Created

- Start Menu: AI Eagle Eye
- Desktop: (optional)
- Startup: (optional)

---

## Uninstall

### Method 1: Control Panel

1. Open **Control Panel**
2. Go to **Programs and Features**
3. Select **AI Eagle Eye**
4. Click **Uninstall**

### Method 2: Settings

1. Open **Windows Settings**
2. Go to **Apps > Installed apps**
3. Find **AI Eagle Eye**
4. Click **⋮** (three dots)
5. Select **Uninstall**

### Manual Cleanup

After uninstall, these may remain:
- `C:\Program Files\AI Eagle Eye\` (delete if exists)
- `%APPDATA%\AI Eagle Eye\` (settings)
- `storage\` folder (your recordings)

---

## Next Steps

After installation:

1. ✅ Configure email alerts
2. ✅ Add your cameras
3. ✅ Test email notifications
4. ✅ Adjust detection sensitivity
5. ✅ (Optional) Set up SMS escalation

---

## Need Help?

- **Quick Start:** See `README.md`
- **Logs:** Check `backend\logs\` folder
- **Support:** Review error messages in console

---

🦅 **AI Eagle Eye** - *Watching Over What Matters*
