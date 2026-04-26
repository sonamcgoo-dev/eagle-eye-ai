"""
AI Eagle Eye - Debug Mode
Diagnostics and troubleshooting tools
"""
import sys
import subprocess
from typing import Dict, List
from loguru import logger
from datetime import datetime


class DebugTool:
    """Debugging and diagnostics"""
    
    def __init__(self):
        self.logs: List[str] = []
    
    def log(self, message: str):
        """Add to debug log"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        entry = f"[{timestamp}] {message}"
        self.logs.append(entry)
        logger.debug(entry)
    
    def check_python(self) -> Dict:
        """Check Python installation"""
        self.log("Checking Python...")
        
        return {
            "version": sys.version,
            "path": sys.executable,
            "platform": sys.platform
        }
    
    def check_dependencies(self) -> Dict:
        """Check required packages"""
        self.log("Checking dependencies...")
        
        required = {
            "customtkinter": "GUI",
            "cv2": "Video",
            "PIL": "Images",
            "numpy": "Math",
            "ollama": "AI (optional)",
            "huggingface_hub": "AI cloud (optional)",
            "twilio": "SMS",
            "aiosqlite": "Database"
        }
        
        results = {}
        for package, purpose in required.items():
            try:
                __import__(package)
                results[package] = {"status": "OK", "purpose": purpose}
            except ImportError:
                results[package] = {"status": "MISSING", "purpose": purpose}
        
        return results
    
    def check_camera(self, camera_index: int = 0) -> Dict:
        """Check if camera works"""
        self.log(f"Testing camera {camera_index}...")
        
        try:
            import cv2
            
            cap = cv2.VideoCapture(camera_index)
            if not cap.isOpened():
                return {"status": "FAILED", "error": "Cannot open camera"}
            
            ret, frame = cap.read()
            cap.release()
            
            if ret:
                return {
                    "status": "OK",
                    "resolution": f"{frame.shape[1]}x{frame.shape[0]}",
                    "working": True
                }
            else:
                return {"status": "FAILED", "error": "Cannot read frame"}
                
        except Exception as e:
            return {"status": "ERROR", "error": str(e)}
    
    def check_email(self) -> Dict:
        """Check email configuration"""
        from app.core.config import settings
        
        self.log("Checking email config...")
        
        if not settings.smtp_username:
            return {"status": "NOT_CONFIGURED", "error": "No SMTP username"}
        
        if not settings.smtp_password:
            return {"status": "NOT_CONFIGURED", "error": "No SMTP password"}
        
        # Try to connect
        try:
            import smtplib
            server = smtplib.SMTP(settings.smtp_server, settings.smtp_port)
            server.starttls()
            server.login(settings.smtp_username, settings.smtp_password)
            server.quit()
            
            return {"status": "OK", "server": settings.smtp_server}
        except Exception as e:
            return {"status": "FAILED", "error": str(e)}
    
    def check_ollama(self) -> Dict:
        """Check Ollama availability"""
        self.log("Checking Ollama...")
        
        try:
            import ollama
            client = ollama.Client()
            models = client.list()
            
            return {
                "status": "OK",
                "models": len(models.get('models', [])),
                "running": True
            }
        except Exception as e:
            return {
                "status": "NOT_AVAILABLE",
                "error": str(e),
                "hint": "Run: ollama serve"
            }
    
    def check_storage(self) -> Dict:
        """Check storage space"""
        import shutil
        
        self.log("Checking storage...")
        
        try:
            total, used, free = shutil.disk_usage(".")
            
            return {
                "total_gb": total // (2**30),
                "used_gb": used // (2**30),
                "free_gb": free // (2**30),
                "status": "OK" if free > 1024**3 else "LOW"
            }
        except Exception as e:
            return {"status": "ERROR", "error": str(e)}
    
    def run_all_checks(self) -> Dict:
        """Run all diagnostic checks"""
        self.log("=== Starting diagnostic checks ===")
        
        results = {
            "timestamp": datetime.now().isoformat(),
            "python": self.check_python(),
            "dependencies": self.check_dependencies(),
            "camera": self.check_camera(),
            "email": self.check_email(),
            "ollama": self.check_ollama(),
            "storage": self.check_storage()
        }
        
        # Summary
        issues = []
        for check, result in results.items():
            if isinstance(result, dict) and result.get("status") in ["FAILED", "MISSING", "ERROR"]:
                issues.append(f"{check}: {result.get('status')}")
        
        results["summary"] = {
            "total_checks": len(results) - 1,
            "issues": len(issues),
            "healthy": len(issues) == 0,
            "issues_list": issues
        }
        
        self.log(f"Diagnostic complete: {len(issues)} issues found")
        return results
    
    def get_logs(self) -> List[str]:
        """Get debug logs"""
        return self.logs[-50:]  # Last 50 entries
    
    def clear_logs(self):
        """Clear debug logs"""
        self.logs.clear()


# Global debug instance
debug_tool = DebugTool()


def enable_debug_logging():
    """Enable verbose debug logging"""
    logger.remove()
    logger.add(
        "storage/logs/debug_{time}.log",
        level="DEBUG",
        rotation="10 MB",
        retention="3 days"
    )
    logger.add(sys.stderr, level="DEBUG")
    logger.info("Debug logging enabled")
