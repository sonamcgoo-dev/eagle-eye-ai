"""
AI Eagle Eye - Desktop Application
Lightweight, fast, with debug mode
"""

import sys
from datetime import datetime
from tkinter import messagebox

import customtkinter as ctk

# App info
APP_NAME = "AI Eagle Eye"
APP_VERSION = "1.0.0"
APP_ICON = "🦅"


class AIEagleEyeApp(ctk.CTk):
    """Main Application - Optimized"""

    def __init__(self, debug_mode: bool = False):
        super().__init__()

        self.debug_mode = debug_mode

        # Window
        self.title(f"{APP_ICON} {APP_NAME} v{APP_VERSION}")
        self.geometry("1200x800")
        self.minsize(1000, 700)

        # Theme
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("dark-blue")

        # State
        self.cameras = []
        self.events = []
        self.current_page = None

        # Build UI
        self._create_sidebar()
        self._create_main_area()
        self._create_status_bar()

        # Protocol
        self.protocol("WM_DELETE_WINDOW", self._on_closing)

        # Debug
        if self.debug_mode:
            self._show_debug_info()

    def _create_sidebar(self):
        """Lightweight sidebar"""
        self.sidebar = ctk.CTkFrame(self, width=180, corner_radius=0)
        self.sidebar.pack(side="left", fill="y")

        # Logo
        ctk.CTkLabel(
            self.sidebar,
            text=f"{APP_ICON}\n{APP_NAME}",
            font=ctk.CTkFont(size=20, weight="bold"),
        ).pack(pady=20)

        # Nav buttons
        buttons = [
            ("📊 Dashboard", self._show_dashboard),
            ("📹 Live", self._show_live),
            ("🎬 Recordings", self._show_recordings),
            ("⚙️ Settings", self._show_settings),
        ]

        if self.debug_mode:
            buttons.append(("🐛 Debug", self._show_debug))

        for text, cmd in buttons:
            ctk.CTkButton(
                self.sidebar, text=text, command=cmd, height=45, anchor="w", padx=15
            ).pack(fill="x", padx=10, pady=5)

        # Status
        self.status_label = ctk.CTkLabel(
            self.sidebar, text="● Ready", text_color="green"
        )
        self.status_label.pack(side="bottom", pady=20)

    def _create_main_area(self):
        """Main content"""
        self.main_frame = ctk.CTkFrame(self)
        self.main_frame.pack(side="left", fill="both", expand=True, padx=10, pady=10)
        self._show_dashboard()

    def _create_status_bar(self):
        """Bottom status"""
        self.status_bar = ctk.CTkFrame(self, height=30)
        self.status_bar.pack(side="bottom", fill="x")

        ctk.CTkLabel(
            self.status_bar,
            text=f"{APP_NAME} - Local Surveillance",
            text_color="gray",
            font=ctk.CTkFont(size=10),
        ).pack(side="left", padx=10)

        self.time_label = ctk.CTkLabel(
            self.status_bar, text=datetime.now().strftime("%H:%M:%S"), text_color="gray"
        )
        self.time_label.pack(side="right", padx=10)

        self._update_time()

    def _show_dashboard(self):
        """Dashboard page"""
        self._clear_main()

        # Title
        ctk.CTkLabel(
            self.main_frame, text="Dashboard", font=ctk.CTkFont(size=24, weight="bold")
        ).pack(pady=10)

        # Simple stats
        stats_frame = ctk.CTkFrame(self.main_frame)
        stats_frame.pack(fill="x", padx=20, pady=10)

        stats = [
            ("Cameras", f"{len(self.cameras)}", "📹"),
            ("Events Today", "0", "⚠️"),
            ("Storage", "~0 GB", "💾"),
        ]

        for i, (label, value, icon) in enumerate(stats):
            frame = ctk.CTkFrame(stats_frame, width=200, height=80)
            frame.grid(row=0, column=i, padx=10)

            ctk.CTkLabel(frame, text=icon, font=ctk.CTkFont(size=24)).pack()
            ctk.CTkLabel(
                frame, text=value, font=ctk.CTkFont(size=18, weight="bold")
            ).pack()
            ctk.CTkLabel(frame, text=label, text_color="gray").pack()

        # No cameras message
        if not self.cameras:
            ctk.CTkLabel(
                self.main_frame,
                text="No cameras configured\nGo to Settings to add one",
                text_color="gray",
            ).pack(pady=40)

    def _show_live(self):
        """Live view"""
        self._clear_main()

        ctk.CTkLabel(
            self.main_frame, text="Live View", font=ctk.CTkFont(size=24, weight="bold")
        ).pack(pady=10)

        ctk.CTkLabel(self.main_frame, text="No active cameras", text_color="gray").pack(
            pady=40
        )

    def _show_recordings(self):
        """Recordings"""
        self._clear_main()

        ctk.CTkLabel(
            self.main_frame, text="Recordings", font=ctk.CTkFont(size=24, weight="bold")
        ).pack(pady=10)

        ctk.CTkLabel(self.main_frame, text="No recordings yet", text_color="gray").pack(
            pady=40
        )

    def _show_settings(self):
        """Settings"""
        self._clear_main()

        from app.gui.pages import SettingsPage

        self.current_page = SettingsPage(self.main_frame, self)
        self.current_page.pack(fill="both", expand=True)

    def _show_debug(self):
        """Debug page"""
        self._clear_main()

        ctk.CTkLabel(
            self.main_frame,
            text="Debug & Diagnostics",
            font=ctk.CTkFont(size=24, weight="bold"),
        ).pack(pady=10)

        # Run checks button
        ctk.CTkButton(
            self.main_frame, text="Run Diagnostics", command=self._run_diagnostics
        ).pack(pady=10)

        # Results
        self.debug_text = ctk.CTkTextbox(self.main_frame, width=800, height=400)
        self.debug_text.pack(pady=10)

        # Initial info
        self.debug_text.insert("1.0", "Click 'Run Diagnostics' to check system...")

    def _run_diagnostics(self):
        """Run diagnostic checks"""
        from app.services.debug_service import debug_tool

        self.debug_text.delete("1.0", "end")
        self.debug_text.insert("1.0", "Running diagnostics...\n\n")

        results = debug_tool.run_all_checks()

        # Display results
        output = f"""
=== AI Eagle Eye Diagnostics ===
Time: {results["timestamp"]}

Python: {results["python"]["version"][:50]}...

Dependencies:
"""
        for pkg, info in results["dependencies"].items():
            status = "✓" if info["status"] == "OK" else "✗"
            output += f"  {status} {pkg} ({info['purpose']})\n"

        output += f"""
Camera: {results["camera"]["status"]}
Storage: {results["storage"].get("free_gb", "N/A")} GB free
Ollama: {results["ollama"]["status"]}

Summary: {results["summary"]["issues"]} issues
{chr(10).join(results["summary"]["issues_list"]) if results["summary"]["issues_list"] else "All checks passed!"}
"""

        self.debug_text.insert("end", output)

    def _show_debug_info(self):
        """Show debug mode indicator"""
        messagebox.showinfo(
            "Debug Mode", "Debug mode enabled.\n\nUse the Debug tab to run diagnostics."
        )

    def _clear_main(self):
        """Clear main area"""
        for widget in self.main_frame.winfo_children():
            widget.destroy()

    def _update_time(self):
        """Update clock"""
        self.time_label.configure(text=datetime.now().strftime("%H:%M:%S"))
        self.after(1000, self._update_time)

    def _on_closing(self):
        """Close handler"""
        if messagebox.askokcancel("Quit", "Stop AI Eagle Eye?"):
            self.destroy()
            sys.exit(0)


def run_app(debug: bool = False):
    """Launch app"""
    print(f"\n{APP_ICON} {APP_NAME} v{APP_VERSION}")
    print("=" * 50)

    if debug:
        print("DEBUG MODE ENABLED")
        print("=" * 50)

    app = AIEagleEyeApp(debug_mode=debug)
    app.mainloop()


if __name__ == "__main__":
    # Check for debug flag
    debug_mode = "--debug" in sys.argv

    run_app(debug=debug_mode)
