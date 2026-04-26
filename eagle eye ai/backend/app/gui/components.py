"""
AI Eagle Eye - Refined GUI Components
Polished, professional UI elements
"""

from datetime import datetime
from typing import Callable

import customtkinter as ctk
import cv2
import numpy as np
from PIL import Image, ImageTk


class ModernButton(ctk.CTkButton):
    """Modern styled button"""

    def __init__(
        self,
        parent,
        text: str,
        command: Callable,
        icon: str = "",
        width: int = 140,
        **kwargs,
    ):
        super().__init__(
            parent,
            text=f"{icon} {text}" if icon else text,
            command=command,
            width=width,
            height=40,
            corner_radius=8,
            font=ctk.CTkFont(size=13, weight="bold"),
            **kwargs,
        )


class StatusBadge(ctk.CTkFrame):
    """Status indicator badge"""

    def __init__(self, parent, status: str = "online", **kwargs):
        super().__init__(parent, **kwargs)

        colors = {
            "online": "#22c55e",
            "offline": "#71717a",
            "warning": "#eab308",
            "error": "#ef4444",
        }

        self.configure(fg_color="transparent")

        # Dot
        self.dot = ctk.CTkLabel(
            self,
            text="●",
            text_color=colors.get(status, "gray"),
            font=ctk.CTkFont(size=16),
        )
        self.dot.pack(side="left", padx=2)

        # Text
        self.label = ctk.CTkLabel(
            self,
            text=status.capitalize(),
            text_color=colors.get(status, "gray"),
            font=ctk.CTkFont(size=11),
        )
        self.label.pack(side="left", padx=4)

    def update_status(self, status: str):
        """Update status"""
        colors = {
            "online": "#22c55e",
            "offline": "#71717a",
            "warning": "#eab308",
            "error": "#ef4444",
        }

        self.dot.configure(text_color=colors.get(status, "gray"))
        self.label.configure(text=status.capitalize())


class CameraCard(ctk.CTkFrame):
    """Camera display card"""

    def __init__(self, parent, camera_data: dict, **kwargs):
        super().__init__(parent, **kwargs)

        self.camera_id = camera_data.get("id", 0)
        self.camera_name = camera_data.get("name", "Camera")

        self._build_ui()

    def _build_ui(self):
        """Build card UI"""
        # Header
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=10, pady=10)

        ctk.CTkLabel(
            header,
            text=f"📹 {self.camera_name}",
            font=ctk.CTkFont(size=14, weight="bold"),
        ).pack(side="left")

        self.status = StatusBadge(header, "offline")
        self.status.pack(side="right")

        # Video area
        self.video_area = ctk.CTkFrame(self, width=320, height=240)
        self.video_area.pack(padx=10, pady=5)

        # Placeholder
        ctk.CTkLabel(self.video_area, text="No Signal", text_color="gray").place(
            relx=0.5, rely=0.5, anchor="center"
        )

        # Footer
        footer = ctk.CTkFrame(self, fg_color="transparent")
        footer.pack(fill="x", padx=10, pady=5)

        ctk.CTkLabel(
            footer,
            text="Last activity: --:--:--",
            text_color="gray",
            font=ctk.CTkFont(size=10),
        ).pack(side="left")

        # Controls
        btn_frame = ctk.CTkFrame(footer, fg_color="transparent")
        btn_frame.pack(side="right")

        ModernButton(btn_frame, "View", command=lambda: None, width=60, height=30).pack(
            side="left", padx=2
        )

    def update_frame(self, frame: np.ndarray):
        """Update video frame"""
        # Convert BGR to RGB
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        # Resize
        img = Image.fromarray(rgb).resize((320, 240))
        photo = ImageTk.PhotoImage(img)

        # Update
        if hasattr(self, "video_label"):
            self.video_label.configure(image=photo)
            self.video_label.image = photo
        else:
            self.video_label = ctk.CTkLabel(self.video_area, image=photo)
            self.video_label.image = photo
            self.video_label.place(relx=0.5, rely=0.5, anchor="center")

        # Update status
        self.status.update_status("online")


class EventCard(ctk.CTkFrame):
    """Event display card"""

    def __init__(self, parent, event_data: dict, **kwargs):
        super().__init__(parent, **kwargs)

        self.event_id = event_data.get("id", 0)
        self.event_type = event_data.get("event_type", "unknown")
        self.timestamp = event_data.get("timestamp", datetime.now())
        self.severity = event_data.get("severity", "low")

        self._build_ui()

    def _build_ui(self):
        """Build card UI"""
        # Severity color
        colors = {
            "critical": "#ef4444",
            "high": "#f97316",
            "medium": "#eab308",
            "low": "#22c55e",
        }

        # Icons
        icons = {"motion": "🏃", "plate": "🚗", "face": "👤", "object": "📦"}

        # Layout
        self.configure(width=400, height=80)

        # Icon
        icon_label = ctk.CTkLabel(
            self, text=icons.get(self.event_type, "❓"), font=ctk.CTkFont(size=24)
        )
        icon_label.pack(side="left", padx=10, pady=10)

        # Info
        info_frame = ctk.CTkFrame(self, fg_color="transparent")
        info_frame.pack(side="left", fill="both", expand=True, pady=10)

        # Type
        ctk.CTkLabel(
            info_frame,
            text=self.event_type.upper(),
            font=ctk.CTkFont(size=12, weight="bold"),
        ).pack(anchor="w")

        # Time
        if isinstance(self.timestamp, datetime):
            time_str = self.timestamp.strftime("%H:%M:%S")
        else:
            time_str = str(self.timestamp)[:19]

        ctk.CTkLabel(
            info_frame, text=time_str, text_color="gray", font=ctk.CTkFont(size=10)
        ).pack(anchor="w")

        # Severity badge
        badge = ctk.CTkLabel(
            info_frame,
            text=self.severity.upper(),
            text_color=colors.get(self.severity, "white"),
            fg_color=colors.get(self.severity, "gray"),
            font=ctk.CTkFont(size=9, weight="bold"),
            corner_radius=4,
        )
        badge.pack(anchor="w", pady=2)

        # Actions
        actions = ctk.CTkFrame(self, fg_color="transparent")
        actions.pack(side="right", padx=10)

        ModernButton(actions, "View", command=lambda: None, width=60, height=32).pack(
            pady=2
        )


class SettingsSection(ctk.CTkFrame):
    """Settings section container"""

    def __init__(self, parent, title: str, **kwargs):
        super().__init__(parent, **kwargs)

        # Title
        ctk.CTkLabel(self, text=title, font=ctk.CTkFont(size=16, weight="bold")).pack(
            anchor="w", padx=15, pady=(15, 10)
        )

        # Content frame
        self.content = ctk.CTkFrame(self, fg_color="transparent")
        self.content.pack(fill="x", padx=15, pady=(0, 15))

    def add_toggle(
        self, text: str, default: bool = False, command: Callable = None
    ) -> ctk.BooleanVar:
        """Add toggle switch"""
        var = ctk.BooleanVar(value=default)

        ctk.CTkSwitch(
            self.content,
            text=text,
            variable=var,
            command=command,
            font=ctk.CTkFont(size=13),
        ).pack(anchor="w", pady=5)

        return var

    def add_entry(
        self, label: str, placeholder: str = "", password: bool = False
    ) -> ctk.CTkEntry:
        """Add text entry"""
        frame = ctk.CTkFrame(self.content, fg_color="transparent")
        frame.pack(fill="x", pady=5)

        ctk.CTkLabel(frame, text=label, font=ctk.CTkFont(size=12)).pack(anchor="w")

        entry = ctk.CTkEntry(
            frame, placeholder_text=placeholder, show="*" if password else ""
        )
        entry.pack(fill="x")

        return entry

    def add_slider(
        self, label: str, from_: float, to: float, default: float = None
    ) -> ctk.CTkSlider:
        """Add slider"""
        frame = ctk.CTkFrame(self.content, fg_color="transparent")
        frame.pack(fill="x", pady=10)

        ctk.CTkLabel(frame, text=label, font=ctk.CTkFont(size=12)).pack(anchor="w")

        slider = ctk.CTkSlider(
            frame, from_=from_, to=to, number_of_steps=int(to - from_)
        )
        slider.pack(fill="x")

        if default is not None:
            slider.set(default)

        return slider


class LoadingOverlay(ctk.CTkToplevel):
    """Loading overlay"""

    def __init__(self, parent, message: str = "Loading..."):
        super().__init__(parent)

        self.title("")
        self.overrideredirect(True)
        self.configure(fg_color="#000000", bg="#000000")

        # Center on parent
        self.geometry("300x150")
        self.transient(parent)

        # Message
        ctk.CTkLabel(
            self, text=message, text_color="white", font=ctk.CTkFont(size=16)
        ).pack(expand=True)

        # Hide after 2 seconds
        self.after(2000, self.destroy)
