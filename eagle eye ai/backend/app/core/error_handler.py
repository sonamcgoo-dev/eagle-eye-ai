"""
AI Eagle Eye - Robust Error Handling & Logging
Production-ready error management
"""
import sys
import traceback
from datetime import datetime
from pathlib import Path
from loguru import logger
from typing import Optional, Callable, Any
import functools


def setup_logging(debug: bool = False):
    """Configure logging"""
    # Remove default
    logger.remove()
    
    # File logging (always on)
    logger.add(
        "storage/logs/ai_eagle_eye_{time:YYYY-MM-DD}.log",
        rotation="10 MB",
        retention="7 days",
        level="DEBUG" if debug else "INFO",
        format="{time:HH:mm:ss} | {level: <8} | {name}:{line} | {message}"
    )
    
    # Console logging
    logger.add(
        sys.stderr,
        level="DEBUG" if debug else "INFO",
        format="{time:HH:mm:ss} | {level: <8} | {message}"
    )
    
    # Startup message
    logger.info("=" * 60)
    logger.info("🦅 AI Eagle Eye v1.0.0")
    logger.info("=" * 60)


class ErrorHandler:
    """Centralized error handling"""
    
    def __init__(self):
        self.error_count = 0
        self.last_error: Optional[Exception] = None
        self.error_times = []
    
    def handle(self, error: Exception, context: str = "") -> str:
        """Handle error gracefully"""
        self.error_count += 1
        self.last_error = error
        self.error_times.append(datetime.utcnow())
        
        # Clean old errors (last hour)
        cutoff = datetime.utcnow().timestamp() - 3600
        self.error_times = [t for t in self.error_times if t.timestamp() > cutoff]
        
        # Log error
        error_msg = f"{context}: {str(error)}"
        logger.error(error_msg)
        logger.debug(traceback.format_exc())
        
        # Return user-friendly message
        return self._get_user_message(error, context)
    
    def _get_user_message(self, error: Exception, context: str) -> str:
        """Get user-friendly error message"""
        error_str = str(error).lower()
        
        # Common errors
        if "connection" in error_str or "connect" in error_str:
            return "Connection failed. Check your network and try again."
        elif "permission" in error_str or "access" in error_str:
            return "Permission denied. Run as administrator."
        elif "camera" in error_str or "video" in error_str:
            return "Camera error. Check if camera is connected."
        elif "email" in error_str or "smtp" in error_str:
            return "Email failed. Check SMTP settings."
        elif "ollama" in error_str:
            return "Ollama not available. Run: ollama serve"
        elif "memory" in error_str:
            return "Out of memory. Close other applications."
        elif "disk" in error_str or "storage" in error_str:
            return "Storage full. Free up disk space."
        else:
            return f"{context} failed. Check logs for details."
    
    def get_status(self) -> dict:
        """Get error status"""
        return {
            "total_errors": self.error_count,
            "errors_last_hour": len(self.error_times),
            "last_error": str(self.last_error) if self.last_error else None,
            "healthy": self.error_count < 10 and len(self.error_times) < 5
        }


def safe_operation(context: str = "Operation"):
    """Decorator for safe operations"""
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            try:
                return func(*args, **kwargs)
            except Exception as e:
                error_handler = ErrorHandler()
                user_msg = error_handler.handle(e, context)
                raise type(e)(user_msg) from e
        return wrapper
    return decorator


def retry_on_failure(max_attempts: int = 3, delay: float = 1.0):
    """Retry decorator"""
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            last_error = None
            
            for attempt in range(max_attempts):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_error = e
                    logger.warning(f"Attempt {attempt + 1}/{max_attempts} failed: {e}")
                    if attempt < max_attempts - 1:
                        import time
                        time.sleep(delay)
            
            if last_error:
                raise last_error
            return None
        return wrapper
    return decorator


# Global error handler
global_error_handler = ErrorHandler()


def check_system_health() -> dict:
    """Check overall system health"""
    from app.core.config import settings
    
    issues = []
    warnings = []
    
    # Check storage
    import shutil
    try:
        total, used, free = shutil.disk_usage(".")
        free_gb = free / (2**30)
        
        if free_gb < 5:
            issues.append(f"Critical: Only {free_gb:.1f} GB storage free")
        elif free_gb < 10:
            warnings.append(f"Low storage: {free_gb:.1f} GB free")
    except Exception as e:
        issues.append(f"Cannot check storage: {e}")
    
    # Check error rate
    error_status = global_error_handler.get_status()
    if not error_status["healthy"]:
        issues.append(f"High error rate: {error_status['errors_last_hour']} errors/hour")
    
    # Check settings
    if not settings.storage_path.exists():
        try:
            settings.storage_path.mkdir(parents=True, exist_ok=True)
            warnings.append("Created storage directory")
        except:
            issues.append("Cannot create storage directory")
    
    return {
        "healthy": len(issues) == 0,
        "issues": issues,
        "warnings": warnings,
        "timestamp": datetime.now().isoformat()
    }


# Initialize logging on import
setup_logging()
