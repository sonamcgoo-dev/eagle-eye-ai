Here's the updated README with the name changed to sonamcgoo-dev:

# 🦅 Eagle Eye AI – Open Source AI-Powered DVR for Webcams & IP Cameras

> A privacy-focused, local AI surveillance system that runs entirely on your machine — no cloud required.

---

## 🔍 Overview

**Eagle Eye AI** is a lightweight, cross-platform desktop application designed for real-time license plate recognition (LPR), facial detection, and intelligent alerting via email or SMS. Built with privacy in mind, it stores all data locally and supports circular recording with configurable retention periods.

Perfect for home security enthusiasts who want powerful AI capabilities without sacrificing control over their data.

---

## 🌟 Key Features

### ✅ AI Detection
- **License Plate Recognition (LPR)** using EasyOCR
- **Face Recognition** powered by Dlib
- Motion-triggered snapshots
- Confidence scoring & repeat detection tracking

### 📩 Alerting System
- **Email Alerts**: Attach snapshot images directly to emails
- **SMS Escalation (via Twilio)**: Triggered after persistent threats
- Configurable thresholds and recipient lists

### 🎥 Video Management
- Circular recording with auto-overwrite
- Retention policy (default: 7 days)
- Disk space limits and cleanup automation
- Manual export and deletion tools

### 💻 Native Desktop App
- Modern dark-themed GUI built with CustomTkinter
- Live camera feed grid view
- Recordings browser with filters
- Settings panel for easy configuration

---

## 📁 Project Structure

```
ai-dvr/
├── run.bat                  # Quick launcher script
├── README.md                # You are here!
├── QUICKSTART.md            # Step-by-step setup guide
├── backend/
│   ├── __main__.py          # Application entry point
│   ├── requirements.txt      # Python dependencies
│   ├── .env.example         # Sample environment config
│   └── app/
│       ├── desktop_app.py   # Main GUI logic
│       ├── core/config.py   # Settings handler
│       ├── models/database.py
│       ├── services/*.py    # Core logic modules
│       └── gui/pages.py     # Dashboard/Live/Settings pages
```

---

## 🚀 Getting Started

### Prerequisites
- Windows OS recommended (cross-platform support coming soon)
- Python 3.9+
- Pip package manager
- [Optional] Twilio account for SMS alerts

### Installation

#### 1. Clone the Repository
```bash
git clone https://github.com/sonamcgoo-dev/eagle-eye-ai.git
cd eagle-eye-ai/backend
```

#### 2. Set Up Virtual Environment
```bash
python -m venv venv
source venv/bin/activate   # Linux/macOS
venv\Scripts\activate      # Windows
```

#### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

#### 4. Configure Your Settings
Copy `.env.example` to `.env`, then edit credentials:
```bash
cp .env.example .env
nano .env
```

Set up SMTP for email alerts and optionally configure Twilio for SMS notifications.

#### 5. Run the App
```bash
python -m app.desktop_app
```

Or double-click `run.bat`.

---

## 🛠️ Configuration Guide

Edit values in `.env`:

| Variable                      | Example Value               | Description                         |
|------------------------------|-----------------------------|-------------------------------------|
| `SMTP_USERNAME`              | your_email@gmail.com        | Sender email address                |
| `SMTP_PASSWORD`              | abcdefghijklmnop            | App-specific password               |
| `EMAIL_TO`                   | alert@example.com           | Recipient(s)                            |
| `TWILIO_ACCOUNT_SID`         | ACXXXXXXXXXXXXXXXXX         | From Twilio dashboard               |
| `TWILIO_AUTH_TOKEN`          | XXXXXXXXXXXXXXXXXXXXXXXXX   | From Twilio dashboard               |
| `TWILIO_PHONE`               | +1234567890                 | Twilio phone number                 |
| `ESCALATION_PHONE`           | +0987654321                 | Your personal number                |
| `MAX_STORAGE_GB`             | 50                          | Max disk usage allowed              |
| `VIDEO_RETENTION_DAYS`       | 7                           | Auto-delete older than this         |

---

## 🧠 How It Works

### Detection Flow
1. Cameras stream live video
2. Frames analyzed by AI models for plates/faces
3. Matches saved as snapshots and logged
4. If new or repeated matches found:
   - Send email alert with image attachment
5. If same threat persists beyond threshold:
   - Send SMS escalation

### Storage Policy
- Segments recorded every 15 minutes
- Oldest files deleted automatically when:
  - Older than `VIDEO_RETENTION_DAYS`
  - Disk usage exceeds `MAX_STORAGE_GB`

---

## 🔐 Privacy & Compliance

- All processing happens **locally**
- No internet access unless sending alerts
- Automatic deletion ensures minimal data retention
- Optional recording notices can be enabled

---

## 📜 License

This project is licensed under the MIT License – see the [LICENSE](./LICENSE) file for details.

---

## 👥 Contributing

Contributions welcome! Please fork the repo and submit pull requests.

For feature ideas, bug reports, or questions, feel free to open an issue.

---

## 📞 Support / Troubleshooting

Check logs at:
```
backend/logs/app.log
```

Database location:
```
backend/ai_dvr.db
```

Recordings stored in:
```
backend/storage/recordings/
```

Snapshots saved in:
```
backend/storage/snapshots/
```

---

## 📈 Roadmap

Planned improvements include:
- Cross-platform builds (Linux/macOS support)
- Mobile companion app (read-only mode)
- Advanced object detection filters
- Multi-language UI support

---

## ❤️ Credits

Built using:
- [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter)
- [OpenCV](https://opencv.org/)
- [EasyOCR](https://github.com/JaidedAI/EasyOCR)
- [Dlib](http://dlib.net/)
- [Twilio](https://www.twilio.com/)

---

## 📸 Screenshots (Coming Soon!)

*(Placeholder for future screenshots)*

---

Made with ❤️ by sonamcgoo-dev | MIT Licensed | Local First | Privacy Respected

---
