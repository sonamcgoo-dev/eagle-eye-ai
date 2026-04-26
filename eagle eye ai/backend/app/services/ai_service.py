"""
AI Eagle Eye - Lightweight AI Service
Uses Ollama (local) or Hugging Face (cloud) with guardrails
"""

from datetime import datetime
from typing import Dict, List, Optional

from app.core.config import settings
from loguru import logger
from PIL import Image


class AIGuardrails:
    """AI Safety Guardrails"""

    def __init__(self):
        self.min_confidence = settings.min_confidence
        self.max_alerts_per_hour = settings.max_alerts_per_hour
        self.alert_timestamps = []

    def check_confidence(self, confidence: float) -> bool:
        """Reject low confidence detections"""
        return confidence >= self.min_confidence

    def check_rate_limit(self) -> bool:
        """Prevent alert spam"""
        now = datetime.utcnow()
        hour_ago = now.timestamp() - 3600

        # Clean old timestamps
        self.alert_timestamps = [ts for ts in self.alert_timestamps if ts > hour_ago]

        # Check limit
        if len(self.alert_timestamps) >= self.max_alerts_per_hour:
            logger.warning("Alert rate limit reached")
            return False

        # Add new timestamp
        self.alert_timestamps.append(now.timestamp())
        return True

    def validate_detection(self, detection: Dict) -> bool:
        """Validate detection passes all guardrails"""
        if not settings.enable_guardrails:
            return True

        # Check confidence
        if not self.check_confidence(detection.get("confidence", 0)):
            logger.debug(f"Low confidence: {detection.get('confidence')}")
            return False

        # Check rate limit
        if not self.check_rate_limit():
            return False

        return True


class OllamaService:
    """Local AI via Ollama (lightweight, private)"""

    def __init__(self):
        self.host = settings.ollama_host
        self.model = settings.ollama_model
        self.enabled = False
        self.client = None

    def initialize(self):
        """Initialize Ollama connection"""
        try:
            import ollama

            self.client = ollama.Client(host=self.host)

            # Test connection
            self.client.list()
            self.enabled = True
            logger.info(f"Ollama connected: {self.model}")
        except Exception as e:
            logger.warning(f"Ollama not available: {e}")
            logger.info("Install: ollama serve")
            self.enabled = False

    def analyze_image(
        self, image_path: str, prompt: str = "What's in this image?"
    ) -> Optional[Dict]:
        """Analyze image with Ollama LLaVA"""
        if not self.enabled:
            return None

        try:
            response = self.client.generate(
                model=self.model, prompt=prompt, images=[image_path], stream=False
            )

            return {
                "text": response["response"],
                "confidence": 0.8,  # Ollama doesn't provide confidence
                "model": "ollama/llava",
            }
        except Exception as e:
            logger.error(f"Ollama analysis failed: {e}")
            return None

    def detect_objects(self, image_path: str) -> List[Dict]:
        """Detect objects in image"""
        result = self.analyze_image(
            image_path,
            "List all objects, people, vehicles, and license plates you see. Return as JSON.",
        )

        if not result:
            return []

        # Parse response (simplified)
        return [
            {
                "type": "object",
                "label": result["text"][:100],
                "confidence": result["confidence"],
            }
        ]

    def read_plate(self, image_path: str) -> Optional[str]:
        """Read license plate from image"""
        result = self.analyze_image(
            image_path,
            "Read any license plate text you see. Return only the plate text, nothing else.",
        )

        if result:
            return result["text"].strip().upper()
        return None

    def recognize_face(self, image_path: str) -> Optional[Dict]:
        """Describe face in image"""
        result = self.analyze_image(
            image_path,
            "Describe any face you see. Age range, gender, distinguishing features. Return as JSON.",
        )

        if result:
            return {"description": result["text"], "confidence": result["confidence"]}
        return None


class HuggingFaceService:
    """Cloud AI via Hugging Face (powerful, requires API key)"""

    def __init__(self):
        self.api_key = settings.hf_api_key
        self.model = settings.hf_model
        self.enabled = bool(self.api_key)
        self.client = None

    def initialize(self):
        """Initialize HF connection"""
        if not self.enabled:
            logger.info("Hugging Face: No API key set")
            return

        try:
            from huggingface_hub import InferenceClient

            self.client = InferenceClient(token=self.api_key)
            logger.info(f"Hugging Face connected: {self.model}")
        except Exception as e:
            logger.error(f"HF init failed: {e}")
            self.enabled = False

    def analyze_image(
        self, image_path: str, task: str = "object-detection"
    ) -> Optional[Dict]:
        """Analyze image with HF model"""
        if not self.enabled:
            return None

        try:
            image = Image.open(image_path)

            if task == "object-detection":
                result = self.client.object_detection(image)
                return {"objects": result, "model": "hf/florence-2"}
            elif task == "image-to-text":
                result = self.client.image_to_text(image)
                return {"text": result[0]["generated_text"], "model": "hf/florence-2"}
        except Exception as e:
            logger.error(f"HF analysis failed: {e}")
            return None

    def detect_objects(self, image_path: str) -> List[Dict]:
        """Detect objects"""
        result = self.analyze_image(image_path, "object-detection")
        if not result:
            return []

        return [
            {"type": "object", "label": obj["label"], "confidence": obj["score"]}
            for obj in result.get("objects", [])
        ]


class AIService:
    """Main AI Service - Unified interface"""

    def __init__(self):
        self.provider = settings.ai_provider
        self.guardrails = AIGuardrails()

        # Initialize AI backend
        if self.provider == "ollama":
            self.backend = OllamaService()
        else:
            self.backend = HuggingFaceService()

        self.initialized = False

    def initialize(self):
        """Initialize AI service"""
        logger.info(f"Initializing AI: {self.provider}")
        self.backend.initialize()
        self.initialized = True

    def process_detection(self, image_path: str, detection_type: str = "all") -> Dict:
        """
        Process image for detections
        Returns: {plates: [], faces: [], objects: [], alert: bool}
        """
        result = {
            "plates": [],
            "faces": [],
            "objects": [],
            "alert": False,
            "analysis": None,
        }

        if not self.initialized:
            return result

        # Get detections from AI
        detections = self.backend.detect_objects(image_path)

        # Apply guardrails
        valid_detections = [
            d for d in detections if self.guardrails.validate_detection(d)
        ]

        # Categorize
        for det in valid_detections:
            label = det.get("label", "").lower()

            # Simple categorization
            if any(x in label for x in ["car", "vehicle", "plate", "license"]):
                result["plates"].append(det)
                result["alert"] = True
            elif any(x in label for x in ["person", "face", "human"]):
                result["faces"].append(det)
                result["alert"] = True
            else:
                result["objects"].append(det)

        # Get detailed analysis
        result["analysis"] = self.backend.analyze_image(
            image_path,
            "Describe what you see in detail. Note any people, vehicles, or license plates.",
        )

        logger.info(
            f"Detection: {len(result['plates'])} plates, {len(result['faces'])} faces"
        )
        return result

    def read_license_plate(self, image_path: str) -> Optional[str]:
        """Read license plate text"""
        if hasattr(self.backend, "read_plate"):
            return self.backend.read_plate(image_path)
        return None

    def is_available(self) -> bool:
        """Check if AI service is available"""
        return self.initialized and self.backend.enabled


# Global instance
ai_service = AIService()
