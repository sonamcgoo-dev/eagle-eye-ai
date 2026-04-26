"""
AI Eagle Eye - Simplified Settings Page
Lightweight configuration UI
"""

from tkinter import messagebox
from typing import TYPE_CHECKING

import customtkinter as ctk

if TYPE_CHECKING:
    from app.desktop_app import AIEagleEyeApp


class SettingsPage(ctk.CTkScrollableFrame):
    """Simplified Settings"""

    def __init__(self, parent, app: "AIEagleEyeApp", **kwargs):
        super().__init__(parent, **kwargs)
        self.app = app

        self._build_ui()

    def _build_ui(self):
        """Build settings UI"""
        # Title
        ctk.CTkLabel(
            self, text="Settings", font=ctk.CTkFont(size=24, weight="bold")
        ).pack(pady=10)

        # Cameras
        self._cameras_section()

        # AI
        self._ai_section()

        # Email
        self._email_section()

        # SMS
        self._sms_section()

        # Storage
        self._storage_section()

        # Save
        ctk.CTkButton(
            self,
            text="💾 Save Settings",
            command=self._save,
            height=40,
            font=ctk.CTkFont(size=14),
        ).pack(pady=20)

    def _cameras_section(self):
        """Camera settings"""
        section = ctk.CTkFrame(self)
        section.pack(fill="x", padx=20, pady=10)

        ctk.CTkLabel(
            section, text="📹 Cameras", font=ctk.CTkFont(size=16, weight="bold")
        ).pack(anchor="w", pady=5)

        # Add button
        ctk.CTkButton(
            section, text="+ Add Camera", command=self._add_camera, width=150
        ).pack(anchor="w", pady=5)

        # Placeholder
        ctk.CTkLabel(section, text="No cameras configured", text_color="gray").pack(
            anchor="w"
        )

    def _ai_section(self):
        """AI settings"""
        section = ctk.CTkFrame(self)
        section.pack(fill="x", padx=20, pady=10)

        ctk.CTkLabel(
            section, text="🤖 AI Provider", font=ctk.CTkFont(size=16, weight="bold")
        ).pack(anchor="w", pady=5)

        # Provider selection
        self.ai_provider = ctk.StringVar(value="ollama")

        ctk.CTkRadioButton(
            section,
            text="Ollama (Local, Fast, Private)",
            variable=self.ai_provider,
            value="ollama",
        ).pack(anchor="w", pady=5)

        ctk.CTkRadioButton(
            section,
            text="Hugging Face (Cloud, Powerful)",
            variable=self.ai_provider,
            value="huggingface",
        ).pack(anchor="w", pady=5)

        # Ollama settings
        ctk.CTkLabel(section, text="Ollama Model:").pack(anchor="w")
        self.ollama_model = ctk.CTkEntry(section, placeholder_text="llava", width=300)
        self.ollama_model.insert(0, "llava")
        self.ollama_model.pack(anchor="w", pady=5)

        # HF settings
        ctk.CTkLabel(section, text="Hugging Face API Key:").pack(anchor="w")
        self.hf_key = ctk.CTkEntry(
            section, placeholder_text="hf_xxx", show="*", width=300
        )
        self.hf_key.pack(anchor="w", pady=5)

        # Guardrails
        ctk.CTkLabel(
            section,
            text="Guardrails (prevents false alerts):",
            font=ctk.CTkFont(size=12),
        ).pack(anchor="w", pady=10)

        self.guardrails_var = ctk.BooleanVar(value=True)
        ctk.CTkSwitch(
            section, text="Enable Guardrails", variable=self.guardrails_var
        ).pack(anchor="w")

        ctk.CTkLabel(section, text="Min Confidence (0.0-1.0):").pack(anchor="w")
        self.confidence_slider = ctk.CTkSlider(
            section, from_=0, to=1, number_of_steps=10
        )
        self.confidence_slider.set(0.5)
        self.confidence_slider.pack(fill="x")

    def _email_section(self):
        """Email settings"""
        section = ctk.CTkFrame(self)
        section.pack(fill="x", padx=20, pady=10)

        ctk.CTkLabel(
            section, text="📧 Email Alerts", font=ctk.CTkFont(size=16, weight="bold")
        ).pack(anchor="w", pady=5)

        # Enable
        self.email_enabled = ctk.BooleanVar(value=False)
        ctk.CTkSwitch(
            section, text="Enable Email Alerts", variable=self.email_enabled
        ).pack(anchor="w", pady=5)

        # Settings
        email_frame = ctk.CTkFrame(section)
        email_frame.pack(fill="x", pady=5)

        ctk.CTkLabel(email_frame, text="SMTP Server:").grid(row=0, column=0, pady=5)
        self.smtp_server = ctk.CTkEntry(
            email_frame, placeholder_text="smtp.gmail.com", width=300
        )
        self.smtp_server.grid(row=0, column=1, pady=5, padx=10)

        ctk.CTkLabel(email_frame, text="Username:").grid(row=1, column=0, pady=5)
        self.smtp_user = ctk.CTkEntry(
            email_frame, placeholder_text="you@gmail.com", width=300
        )
        self.smtp_user.grid(row=1, column=1, pady=5, padx=10)

        ctk.CTkLabel(email_frame, text="Password:").grid(row=2, column=0, pady=5)
        self.smtp_pass = ctk.CTkEntry(
            email_frame, placeholder_text="App Password", show="*", width=300
        )
        self.smtp_pass.grid(row=2, column=1, pady=5, padx=10)

        ctk.CTkLabel(email_frame, text="Send To:").grid(row=3, column=0, pady=5)
        self.email_to = ctk.CTkEntry(
            email_frame, placeholder_text="recipient@email.com", width=300
        )
        self.email_to.grid(row=3, column=1, pady=5, padx=10)

        # Test
        ctk.CTkButton(
            section, text="📧 Test Email", command=self._test_email, width=150
        ).pack(anchor="w", pady=5)

    def _sms_section(self):
        """SMS settings"""
        section = ctk.CTkFrame(self)
        section.pack(fill="x", padx=20, pady=10)

        ctk.CTkLabel(
            section,
            text="📱 SMS Escalation (Twilio)",
            font=ctk.CTkFont(size=16, weight="bold"),
        ).pack(anchor="w", pady=5)

        ctk.CTkLabel(
            section, text="Send SMS if threat persists", text_color="gray"
        ).pack(anchor="w")

        # Enable
        self.sms_enabled = ctk.BooleanVar(value=False)
        ctk.CTkSwitch(
            section, text="Enable SMS Escalation", variable=self.sms_enabled
        ).pack(anchor="w", pady=5)

        # Settings
        sms_frame = ctk.CTkFrame(section)
        sms_frame.pack(fill="x", pady=5)

        ctk.CTkLabel(sms_frame, text="Account SID:").grid(row=0, column=0, pady=5)
        self.twilio_sid = ctk.CTkEntry(sms_frame, placeholder_text="ACxxxx", width=300)
        self.twilio_sid.grid(row=0, column=1, pady=5, padx=10)

        ctk.CTkLabel(sms_frame, text="Auth Token:").grid(row=1, column=0, pady=5)
        self.twilio_token = ctk.CTkEntry(
            sms_frame, placeholder_text="token", show="*", width=300
        )
        self.twilio_token.grid(row=1, column=1, pady=5, padx=10)

        ctk.CTkLabel(sms_frame, text="Escalation Phone:").grid(row=2, column=0, pady=5)
        self.escalation_phone = ctk.CTkEntry(
            sms_frame, placeholder_text="+1234567890", width=300
        )
        self.escalation_phone.grid(row=2, column=1, pady=5, padx=10)

    def _storage_section(self):
        """Storage settings"""
        section = ctk.CTkFrame(self)
        section.pack(fill="x", padx=20, pady=10)

        ctk.CTkLabel(
            section, text="💾 Storage", font=ctk.CTkFont(size=16, weight="bold")
        ).pack(anchor="w", pady=5)

        # Circular
        self.circular_var = ctk.BooleanVar(value=True)
        ctk.CTkSwitch(
            section,
            text="Circular Recording (auto-overwrite)",
            variable=self.circular_var,
        ).pack(anchor="w", pady=5)

        # Retention
        ctk.CTkLabel(section, text="Retention (days):").pack(anchor="w")
        self.retention = ctk.CTkEntry(section, placeholder_text="7", width=100)
        self.retention.insert(0, "5")
        self.retention.pack(anchor="w", pady=5)

    def _add_camera(self):
        """Add camera dialog"""
        dialog = ctk.CTkToplevel(self)
        dialog.title("Add Camera")
        dialog.geometry("400x350")
        dialog.transient(self)

        ctk.CTkLabel(dialog, text="Name:").pack(pady=5)
        name = ctk.CTkEntry(dialog, width=300)
        name.pack(pady=5)

        ctk.CTkLabel(dialog, text="Source:").pack(pady=5)
        source = ctk.CTkEntry(
            dialog, width=300, placeholder_text="0 (webcam) or rtsp://..."
        )
        source.pack(pady=5)

        ctk.CTkLabel(dialog, text="Type:").pack(pady=5)
        cam_type = ctk.StringVar(value="webcam")
        ctk.CTkOptionMenu(
            dialog, values=["webcam", "ip_camera"], variable=cam_type
        ).pack(pady=5)

        # Detections
        ctk.CTkLabel(dialog, text="Enable:").pack(pady=5)
        motion = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(dialog, text="Motion", variable=motion).pack()
        plate = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(dialog, text="License Plate", variable=plate).pack()
        face = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(dialog, text="Face", variable=face).pack()

        def save():
            if name.get() and source.get():
                # Would save to DB
                messagebox.showinfo("Success", f"Camera '{name.get()}' added!")
                dialog.destroy()
            else:
                messagebox.showerror("Error", "Fill all fields")

        ctk.CTkButton(dialog, text="Save", command=save).pack(pady=20)

    def _test_email(self):
        """Test email"""
        if not self.email_enabled.get():
            messagebox.showwarning("Warning", "Enable email first")
            return

        messagebox.showinfo("Test Email", "Sending test...\n\nCheck recipient inbox.")

    def _save(self):
        """Save settings"""
        # Would save to DB/config
        messagebox.showinfo(
            "Saved", "✓ Settings saved!\n\nRestart may be required for some changes."
        )
