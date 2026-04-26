"""
AI Agents for event analysis and smart automation
"""
from typing import Dict, Optional
from datetime import datetime
from loguru import logger

from app.models.database import Event


async def analyze_event(event: Event) -> str:
    """
    Analyze an event using AI agent
    
    This uses LangChain to analyze event context and provide insights
    """
    # Build event context
    context = {
        "event_type": event.event_type,
        "severity": event.severity,
        "timestamp": event.timestamp.isoformat(),
        "camera_id": event.camera_id,
        "metadata": event.metadata,
    }
    
    # For now, return a simple analysis
    # In production, this would call an LLM via LangChain
    analysis = await _run_ai_analysis(context)
    
    return analysis


async def _run_ai_analysis(context: Dict) -> str:
    """Run AI analysis on event context"""
    
    event_type = context.get("event_type", "unknown")
    severity = context.get("severity", "unknown")
    metadata = context.get("metadata", {})
    
    # Event-specific analysis
    if event_type == "face":
        if metadata.get("unknown"):
            return (
                "⚠️ Unknown face detected. This person is not in the known faces database. "
                "Consider reviewing the footage and adding them to known faces if appropriate. "
                f"Confidence: {metadata.get('confidence', 'N/A')}"
            )
        else:
            face_id = metadata.get("face_id", "unknown")
            return (
                f"✓ Known face detected (ID: {face_id}). "
                f"Confidence: {metadata.get('confidence', 0) * 100:.1f}%. "
                "This is an expected detection."
            )
    
    elif event_type == "motion":
        regions = metadata.get("regions", [])
        total_area = sum(r.get("area", 0) for r in regions)
        
        if total_area > 50000:
            return (
                f"🚨 Large motion detected covering {total_area} pixels. "
                f"Number of motion regions: {len(regions)}. "
                "This could indicate significant activity - immediate review recommended."
            )
        elif total_area > 10000:
            return (
                f"⚠️ Moderate motion detected. "
                f"Areas: {[r.get('area', 0) for r in regions]}. "
                "Normal activity level."
            )
        else:
            return "✓ Small motion detected. Likely minor movement or environmental factors."
    
    elif event_type == "object":
        obj_class = metadata.get("class", "unknown")
        confidence = metadata.get("confidence", 0)
        
        # Object-specific messages
        important_objects = ["person", "car", "truck", "animal", "bag"]
        if obj_class.lower() in important_objects:
            return (
                f"⚠️ {obj_class.capitalize()} detected with {confidence * 100:.1f}% confidence. "
                "This is a significant object detection."
            )
        else:
            return (
                f"✓ {obj_class.capitalize()} detected with {confidence * 100:.1f}% confidence."
            )
    
    return f"Event analysis: {event_type} event with {severity} severity."


class AIAgent:
    """
    Main AI Agent for smart automation
    
    This agent can:
    - Analyze events and provide context
    - Make recommendations
    - Automate responses
    - Learn from user feedback
    """
    
    def __init__(self):
        self.enabled = True
        self.analysis_count = 0
    
    async def process_event(self, event: Event) -> Dict:
        """Process an event and return recommendations"""
        if not self.enabled:
            return {"enabled": False}
        
        # Analyze the event
        analysis = await analyze_event(event)
        
        # Generate recommendations
        recommendations = await self._generate_recommendations(event, analysis)
        
        # Determine if alert should be sent
        should_alert = await self._should_send_alert(event, analysis)
        
        self.analysis_count += 1
        
        return {
            "enabled": True,
            "analysis": analysis,
            "recommendations": recommendations,
            "should_alert": should_alert,
            "analysis_count": self.analysis_count,
        }
    
    async def _generate_recommendations(
        self,
        event: Event,
        analysis: str,
    ) -> list:
        """Generate recommendations based on event analysis"""
        recommendations = []
        
        if event.event_type == "face" and event.metadata.get("unknown"):
            recommendations.append({
                "type": "action",
                "priority": "medium",
                "text": "Review footage and consider adding to known faces",
                "action": "review_face",
            })
        
        elif event.event_type == "motion" and event.severity == "high":
            recommendations.append({
                "type": "action",
                "priority": "high",
                "text": "Check live camera feed immediately",
                "action": "view_live",
            })
        
        elif event.event_type == "object":
            obj_class = event.metadata.get("class", "").lower()
            if obj_class in ["person", "car"]:
                recommendations.append({
                    "type": "info",
                    "priority": "medium",
                    "text": f"{obj_class.capitalize()} detected - review if unexpected",
                })
        
        return recommendations
    
    async def _should_send_alert(self, event: Event, analysis: str) -> bool:
        """Determine if an alert should be sent"""
        # High severity events always alert
        if event.severity in ["high", "critical"]:
            return True
        
        # Unknown faces alert
        if event.event_type == "face" and event.metadata.get("unknown"):
            return True
        
        # Important objects
        if event.event_type == "object":
            obj_class = event.metadata.get("class", "").lower()
            if obj_class in ["person", "car", "truck"]:
                return True
        
        return False


# Global agent instance
ai_agent = AIAgent()
