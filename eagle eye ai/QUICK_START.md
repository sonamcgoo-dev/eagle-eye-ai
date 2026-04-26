# 🦅 AI Eagle Eye - Simple Setup

## Quick Start (3 Steps)

### 1. Install Dependencies (One Time)
```bash
cd backend
pip install -r requirements.txt
```

### 2. Configure Email (Optional but Recommended)
Edit `backend\.env`:
```env
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
EMAIL_TO=your-email@gmail.com
ENABLE_EMAIL_ALERTS=true
```

**Gmail Users:**
1. Go to: https://myaccount.google.com/security
2. Enable 2-Step Verification
3. Create App Password for "Mail"
4. Use that password in `.env`

### 3. Run
```bash
# Double-click START.bat
# OR run:
python -m app.desktop_app
```

---

## That's It!

The app will:
- ✓ Create storage folders automatically
- ✓ Open the desktop window
- ✓ Show Settings page first
- ✓ Let you add cameras

---

## Add Camera

1. Click **Settings** tab
2. Click **+ Add Camera**
3. For webcam: enter `0` as source
4. Click **Save**

---

## Optional: Better AI

**Install Ollama** (local, fast, private):
1. Download: https://ollama.ai
2. Run: `ollama pull llava`
3. App will use it automatically

**Or use Hugging Face** (cloud):
1. Get key: https://huggingface.co/settings/tokens
2. Add to `.env`: `HF_API_KEY=hf_xxxxx`

---

## Need Help?

- **Debug Mode:** `python -m app.desktop_app --debug`
- **Cleanup:** Run `cleanup.bat`
- **Logs:** Check `storage\logs\`

---

🦅 **AI Eagle Eye** - *Watching Over What Matters*
