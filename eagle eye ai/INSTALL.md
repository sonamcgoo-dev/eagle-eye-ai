# AI DVR Installation Guide

## Prerequisites

### Required Software

1. **Python 3.11 or higher**
   - Download from: https://python.org/downloads/
   - During installation, check "Add Python to PATH"

2. **Node.js 18 or higher**
   - Download from: https://nodejs.org/
   - Choose the LTS (Long Term Support) version

3. **CMake** (for dlib compilation)
   - Download from: https://cmake.org/download/
   - Or install via winget: `winget install Kitware.CMake`

4. **Visual Studio C++ Build Tools**
   - Download from: https://visualstudio.microsoft.com/visual-cpp-build-tools/
   - Install "Desktop development with C++" workload

## Quick Start (Windows)

### Option 1: PowerShell Script (Recommended)

1. Open PowerShell as Administrator
2. Navigate to the project directory:
   ```powershell
   cd "C:\Users\lord ones\AppData\Local\Programs\Microsoft VS Code\ai-dvr"
   ```

3. Run the setup script:
   ```powershell
   .\setup.ps1
   ```

4. After setup completes, start the application:
   ```powershell
   .\start.bat
   ```

### Option 2: Manual Installation

#### Backend Setup

1. Navigate to backend directory:
   ```cmd
   cd backend
   ```

2. Create virtual environment:
   ```cmd
   python -m venv venv
   ```

3. Activate virtual environment:
   ```cmd
   venv\Scripts\activate
   ```

4. Install dependencies:
   ```cmd
   pip install -r requirements.txt
   ```
   
   **Note**: This may take 5-10 minutes as it compiles dlib and other packages.

5. Create environment file:
   ```cmd
   copy .env.example .env
   ```

#### Frontend Setup

1. Navigate to frontend directory:
   ```cmd
   cd ..\frontend
   ```

2. Install npm dependencies:
   ```cmd
   npm install
   ```

## Running the Application

### Method 1: Start Script

Double-click `start.bat` or run:
```cmd
start.bat
```

This will:
- Start the backend server on http://localhost:8000
- Start the frontend dev server on http://localhost:5173

### Method 2: Manual Start

Open two terminal windows:

**Terminal 1 (Backend):**
```cmd
cd backend
venv\Scripts\activate
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2 (Frontend):**
```cmd
cd frontend
npm run dev
```

## Accessing the Application

Once both servers are running:

- **Frontend UI**: http://localhost:5173
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

## Troubleshooting

### Python Dependencies Fail to Install

**Error**: `dlib` or `face_recognition` fails to install

**Solution**:
1. Install Visual Studio C++ Build Tools
2. Make sure CMake is in your PATH
3. Try installing dlib separately first:
   ```cmd
   pip install dlib --no-cache-dir
   pip install face-recognition --no-cache-dir
   ```

### Port Already in Use

**Error**: `Address already in use` on port 8000 or 5173

**Solution**:
- Change the port in backend: Edit `backend/app/core/config.py`, change `PORT = 8001`
- Change the port in frontend: Edit `frontend/vite.config.ts`, change `port: 5174`

### Camera Not Found

**Error**: Camera fails to open

**Solution**:
- For webcams: Try different camera indices (0, 1, 2)
- For IP cameras: Verify RTSP URL format: `rtsp://username:password@ip_address:554/stream`
- Check if camera is accessible from your network

### WebSocket Connection Fails

**Error**: WebSocket shows "Disconnected"

**Solution**:
- Ensure backend is running on port 8000
- Check firewall settings
- Verify both frontend and backend are on the same network

## Configuration

Edit `backend/.env` to customize:

```env
# Storage settings
STORAGE_PATH=./storage
MAX_STORAGE_GB=100
VIDEO_RETENTION_DAYS=30

# AI settings
FACE_DETECTION_MODEL=hog  # or 'cnn' for better accuracy (slower)
FACE_RECOGNITION_TOLERANCE=0.6  # Lower = stricter matching
MOTION_DETECTION_THRESHOLD=25  # Lower = more sensitive

# Video settings
DEFAULT_FPS=30
DEFAULT_RESOLUTION=1920x1080
SEGMENT_DURATION_MINUTES=10
```

## Storage Structure

The application creates these directories automatically:

```
storage/
├── recordings/    # Continuous video recordings
├── events/        # Event-triggered clips
├── snapshots/     # Event snapshot images
└── faces/         # Known face sample images
```

## First-Time Setup Checklist

- [ ] Python 3.11+ installed and in PATH
- [ ] Node.js 18+ installed and in PATH
- [ ] CMake installed and in PATH
- [ ] Visual Studio C++ Build Tools installed
- [ ] Backend dependencies installed (`pip install -r requirements.txt`)
- [ ] Frontend dependencies installed (`npm install`)
- [ ] `.env` file created in backend directory
- [ ] Backend server starts without errors
- [ ] Frontend server starts without errors
- [ ] Can access http://localhost:5173
- [ ] Can access http://localhost:8000/docs

## Performance Tips

1. **Use HOG for face detection** (default) - faster, works on CPU
2. **Lower camera resolution** if experiencing lag
3. **Reduce FPS** for recording (15-20 FPS is often sufficient)
4. **Enable motion detection** to reduce unnecessary processing
5. **Adjust motion threshold** to reduce false positives

## Next Steps

1. Add your first camera in Settings > Cameras
2. Configure detection settings
3. Add known faces for recognition
4. View live feeds in Live View
5. Review events in Events tab

For more help, check the API documentation at http://localhost:8000/docs
