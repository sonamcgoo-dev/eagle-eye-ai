"""
AI Eagle Eye - Simplified Alert Service
Email and SMS with rate limiting
"""

import smtplib
from datetime import datetime
from email.mime.image import MIMEImage
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path
from typing import Dict, Optional

from app.core.config import settings
from loguru import logger


class RateLimiter:
    """Prevent alert spam"""

    def __init__(self, max_per_hour: int = 20):
        self.max_per_hour = max_per_hour
        self.timestamps = []

    def can_send(self) -> bool:
        """Check if we can send"""
        now = datetime.utcnow().timestamp()
        hour_ago = now - 3600

        # Clean old
        self.timestamps = [t for t in self.timestamps if t > hour_ago]

        # Check limit
        return len(self.timestamps) < self.max_per_hour

    def record(self):
        """Record a send"""
        self.timestamps.append(datetime.utcnow().timestamp())


class AlertService:
    """Simple email/SMS alerts"""

    def __init__(self):
        self.email_limiter = RateLimiter(settings.max_alerts_per_hour)
        self.sms_limiter = RateLimiter(5)  # Max 5 SMS per hour

        # Email config
        self.email_enabled = (
            settings.enable_email_alerts
            and settings.smtp_username
            and settings.smtp_password
        )

        # SMS config
        self.sms_enabled = False
        self.twilio_client = None

        if settings.enable_sms_escalation and settings.twilio_account_sid:
            try:
                from twilio.rest import Client

                self.twilio_client = Client(
                    settings.twilio_account_sid, settings.twilio_auth_token
                )
                self.sms_enabled = True
            except Exception as e:
                logger.error(f"Twilio setup failed: {e}")

    def send_email(
        self,
        subject: str,
        body: str,
        snapshot_path: Optional[str] = None,
        metadata: Optional[Dict] = None,
    ) -> bool:
        """Send email alert"""
        if not self.email_enabled:
            return False

        if not self.email_limiter.can_send():
            logger.warning("Email rate limit reached")
            return False

        try:
            msg = MIMEMultipart()
            msg["From"] = settings.email_from
            msg["To"] = settings.email_to
            msg["Subject"] = f"[AI Eagle Eye] {subject}"

            # Body with timestamp
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            full_body = f"{body}\n\nTime: {timestamp}\n\n--\nAI Eagle Eye"
            msg.attach(MIMEText(full_body, "plain"))

            # Attach snapshot
            if snapshot_path and Path(snapshot_path).exists():
                with open(snapshot_path, "rb") as f:
                    img = MIMEImage(f.read())
                    msg.attach(img)

            # Send
            server = smtplib.SMTP(settings.smtp_server, settings.smtp_port)
            server.starttls()
            server.login(settings.smtp_username, settings.smtp_password)
            server.send_message(msg)
            server.quit()

            self.email_limiter.record()
            logger.info(f"Email sent: {subject}")
            return True

        except Exception as e:
            logger.error(f"Email failed: {e}")
            return False

    def send_sms(self, message: str) -> bool:
        """Send SMS escalation"""
        if not self.sms_enabled or not self.twilio_client:
            return False

        if not self.sms_limiter.can_send():
            logger.warning("SMS rate limit reached")
            return False

        try:
            msg = f"🦅 AI Eagle Eye: {message}"

            self.twilio_client.messages.create(
                body=msg, from_=settings.twilio_phone, to=settings.escalation_phone
            )

            self.sms_limiter.record()
            logger.info("SMS sent")
            return True

        except Exception as e:
            logger.error(f"SMS failed: {e}")
            return False

    def send_detection_alert(
        self,
        detection_type: str,
        details: str,
        snapshot_path: str,
        camera_name: str = "Unknown",
    ) -> bool:
        """Send detection alert"""
        subject = f"{detection_type} Detected - {camera_name}"
        body = f"""
{detection_type} detected by AI Eagle Eye.

Camera: {camera_name}
Details: {details}

Please review the attached snapshot.
"""
        return self.send_email(subject, body, snapshot_path)

    def send_escalation(
        self, threat_type: str, duration_minutes: int, camera_name: str
    ) -> bool:
        """Send SMS escalation for persistent threat"""
        message = (
            f"PERSISTENT THREAT: {threat_type} at {camera_name} "
            f"for {duration_minutes} minutes. Investigate now!"
        )
        return self.send_sms(message)


# Global instance
alert_service = AlertService()
