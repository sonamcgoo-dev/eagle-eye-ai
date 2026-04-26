"""
AI Eagle Eye - Main Entry Point
Optimized startup with error handling
"""

import asyncio
import os
import sys

# Add app to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def check_prerequisites():
    """Check prerequisites before starting"""
    from loguru import logger

    errors = []
    warnings = []

    # Python version
    if sys.version_info < (3, 11):
        errors.append("Python 3.11+ required")

    # Critical packages
    critical = ["customtkinter", "cv2", "PIL", "numpy"]
    for pkg in critical:
        try:
            __import__(pkg)
        except ImportError:
            errors.append(f"Missing: {pkg}")

    # Optional packages
    optional = {
        "ollama": "Local AI",
        "huggingface_hub": "Cloud AI",
        "twilio": "SMS alerts",
    }
    for pkg, purpose in optional.items():
        try:
            __import__(pkg)
        except ImportError:
            warnings.append(f"Optional: {pkg} ({purpose})")

    # Log results
    for error in errors:
        logger.error(f"❌ {error}")

    for warning in warnings:
        logger.warning(f"⚠️ {warning}")

    if errors:
        logger.error("\nFix errors and try again")
        return False

    logger.success("✓ All prerequisites met")
    return True


def create_directories():
    """Create required directories"""
    from app.core.config import settings

    dirs = [
        settings.storage_path,
        settings.storage_path / "recordings",
        settings.storage_path / "snapshots",
        settings.storage_path / "logs",
    ]

    for dir_path in dirs:
        dir_path.mkdir(parents=True, exist_ok=True)


async def initialize_services():
    """Initialize all services"""
    from app.core.database import db_manager
    from app.services.ai_service import ai_service
    from loguru import logger

    logger.info("Initializing services...")

    # Database
    logger.info("Database...")
    await db_manager.initialize()

    # AI
    logger.info("AI service...")
    ai_service.initialize()

    # Video
    logger.info("Video service...")
    # Lazy init - cameras added on demand

    # Alerts
    logger.info("Alert service...")
    # Lazy init - configured in settings

    logger.success("✓ All services initialized")


def start_app(debug: bool = False):
    """Start the application"""
    from loguru import logger

    try:
        # Check prerequisites
        if not check_prerequisites():
            input("\nPress Enter to exit...")
            return 1

        # Create directories
        create_directories()

        # Initialize services
        asyncio.run(initialize_services())

        # Start GUI
        logger.info("Starting GUI...")
        from app.desktop_app import run_app

        run_app(debug=debug)

        return 0

    except KeyboardInterrupt:
        logger.info("\nShutting down...")
        return 0
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        import traceback

        logger.debug(traceback.format_exc())
        input("\nPress Enter to exit...")
        return 1


if __name__ == "__main__":
    # Debug mode
    debug_mode = "--debug" in sys.argv

    # Enable debug logging
    if debug_mode:
        from loguru import logger

        logger.remove()
        logger.add(sys.stderr, level="DEBUG")
        print("\n🔍 DEBUG MODE ENABLED\n")

    # Run
    sys.exit(start_app(debug=debug_mode))
