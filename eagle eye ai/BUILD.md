# Build Configuration

## Backend Build Commands

```bash
# Install dependencies
pip install -r requirements.txt

# Run development server
python -m uvicorn app.main:app --reload

# Run production server
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000

# Run tests (when added)
pytest
```

## Frontend Build Commands

```bash
# Install dependencies
npm install

# Development server
npm run dev

# Production build
npm run build

# Preview production build
npm run preview

# Linting
npm run lint
```

## Production Deployment

### Backend

```bash
# Create optimized installation
pip install --no-cache-dir -r requirements.txt

# Run with production settings
PYTHON_ENV=production uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

### Frontend

```bash
# Build for production
npm run build

# Serve the dist directory
npm preview --host 0.0.0.0 --port 4173
```

## System Requirements

### Minimum
- CPU: Intel Core i5 or equivalent
- RAM: 8 GB
- Storage: 50 GB free space
- GPU: Integrated graphics (for basic operation)

### Recommended
- CPU: Intel Core i7 or equivalent
- RAM: 16 GB
- Storage: 500 GB+ SSD (for recordings)
- GPU: NVIDIA GTX 1060+ (for faster AI processing)

### For Multiple Cameras (4+)
- CPU: Intel Core i9 or AMD Ryzen 9
- RAM: 32 GB
- Storage: 1 TB+ NVMe SSD
- GPU: NVIDIA RTX 3060+ with CUDA support
