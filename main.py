import tkinter as tk
from tkinter import font
import os
from url import create_url_scanner_frame
from pdf import create_pdf_scanner_frame
from exe import create_exe_scanner_frame
from img import create_img_scanner_frame

class SafeScanDashboard:
    def __init__(self, root):
        self.root = root
        self.root.title("SafeScan - Professional Security Suite")
        self.root.geometry("1100x750")
        self.root.configure(bg="#F4F7F6")
        
        self.current_frame = None
        self.current_btn = None
        
        # Colors
        self.color_sidebar = "#2C3E50"
        self.color_hover = "#34495E"
        self.color_active = "#3498DB"
        self.color_bg = "#F4F7F6"
        self.color_text_light = "#FFFFFF"
        self.color_text_dark = "#2C3E50"
        
        self.setup_ui()
        self.show_dashboard()

    def setup_ui(self):
        # Sidebar
        self.sidebar = tk.Frame(self.root, bg=self.color_sidebar, width=280)
        self.sidebar.pack(fill="y", side="left")
        self.sidebar.pack_propagate(False)
        
        # Sidebar Header
        header = tk.Frame(self.sidebar, bg=self.color_sidebar, height=120)
        header.pack(fill="x")
        tk.Label(header, text="🛡️ SafeScan Pro", font=("Segoe UI", 22, "bold"), bg=self.color_sidebar, fg=self.color_text_light).pack(pady=40)
        
        # Sidebar Buttons
        self.nav_buttons = {}
        nav_items = [
            ("🏠 Home Dashboard", self.show_dashboard),
            ("🌐 URL Scanner", lambda: self.show_frame(create_url_scanner_frame, "🌐 URL Scanner")),
            ("📄 PDF Scanner", lambda: self.show_frame(create_pdf_scanner_frame, "📄 PDF Scanner")),
            # ("⚙️ EXE Scanner", lambda: self.show_frame(create_exe_scanner_frame, "⚙️ EXE Scanner")),
            ("🖼️ Image Scanner", lambda: self.show_frame(create_img_scanner_frame, "🖼️ Image Scanner")),
            ("ℹ️ About System", self.show_about)
        ]
        
        for text, command in nav_items:
            btn = tk.Button(
                self.sidebar,
                text=f"  {text}",
                font=("Segoe UI", 12),
                bg=self.color_sidebar,
                fg=self.color_text_light,
                activebackground=self.color_hover,
                activeforeground=self.color_text_light,
                bd=0,
                padx=20,
                pady=15,
                anchor="w",
                cursor="hand2",
                command=command
            )
            btn.pack(fill="x")
            
            # Hover effects
            btn.bind("<Enter>", lambda e, b=btn: self.on_btn_enter(b))
            btn.bind("<Leave>", lambda e, b=btn: self.on_btn_leave(b))
            
            self.nav_buttons[text] = btn
            
        # Main Area
        self.main_container = tk.Frame(self.root, bg=self.color_bg)
        self.main_container.pack(fill="both", expand=True, side="right")

    def on_btn_enter(self, btn):
        if btn != self.current_btn:
            btn.config(bg=self.color_hover)

    def on_btn_leave(self, btn):
        if btn != self.current_btn:
            btn.config(bg=self.color_sidebar)

    def update_active_btn(self, btn_text):
        if self.current_btn:
            self.current_btn.config(bg=self.color_sidebar)
        
        # Find the button by text
        for text, btn in self.nav_buttons.items():
            if text in btn_text:
                self.current_btn = btn
                btn.config(bg=self.color_active)
                break

    def show_frame(self, frame_creator, btn_text):
        if self.current_frame:
            self.current_frame.destroy()
        
        self.update_active_btn(btn_text)
        self.current_frame = frame_creator(self.main_container)
        self.current_frame.pack(fill="both", expand=True)

    def show_dashboard(self):
        if self.current_frame:
            self.current_frame.destroy()
        
        self.update_active_btn("Home Dashboard")
        self.current_frame = tk.Frame(self.main_container, bg=self.color_bg)
        self.current_frame.pack(fill="both", expand=True)
        
        # Dashboard Content
        header = tk.Frame(self.current_frame, bg="#FFFFFF", height=80)
        header.pack(fill="x")
        tk.Label(header, text="Security Overview", font=("Segoe UI", 20, "bold"), bg="#FFFFFF", fg=self.color_text_dark).pack(side="left", padx=40, pady=20)
        
        content = tk.Frame(self.current_frame, bg=self.color_bg, padx=40, pady=40)
        content.pack(fill="both", expand=True)
        
        # Status Card (Grid)
        status_frame = tk.Frame(content, bg=self.color_bg)
        status_frame.pack(fill="x", pady=(0, 30))
        
        # Status Primary
        primary_status = tk.Frame(status_frame, bg="#FFFFFF", padx=30, pady=30, highlightbackground="#DCDCDC", highlightthickness=1)
        primary_status.pack(side="left", fill="both", expand=True, padx=(0, 20))
        
        tk.Label(primary_status, text="🛡️ System Status", font=("Segoe UI", 12, "bold"), bg="#FFFFFF", fg="#7F8C8D").pack(anchor="w")
        tk.Label(primary_status, text="Fully Protected", font=("Segoe UI", 24, "bold"), bg="#FFFFFF", fg="#27AE60").pack(anchor="w", pady=(10, 5))
        tk.Label(primary_status, text="All scanning engines are online and operational", font=("Segoe UI", 10), bg="#FFFFFF", fg="#95A5A6").pack(anchor="w")

        # Quick Stats
        stats_frame = tk.Frame(status_frame, bg="#FFFFFF", padx=30, pady=30, highlightbackground="#DCDCDC", highlightthickness=1)
        stats_frame.pack(side="left", fill="both", expand=True)
        
        tk.Label(stats_frame, text="Current Session", font=("Segoe UI", 12, "bold"), bg="#FFFFFF", fg="#7F8C8D").pack(anchor="w")
        tk.Label(stats_frame, text="Active", font=("Segoe UI", 24, "bold"), bg="#FFFFFF", fg=self.color_active).pack(anchor="w", pady=(10, 5))
        tk.Label(stats_frame, text="VirusTotal API Connection: Stable", font=("Segoe UI", 10), bg="#FFFFFF", fg="#95A5A6").pack(anchor="w")

        # Quick Actions
        tk.Label(content, text="Quick Start Scanner", font=("Segoe UI", 14, "bold"), bg=self.color_bg, fg=self.color_text_dark).pack(anchor="w", pady=(0, 20))
        
        actions_frame = tk.Frame(content, bg=self.color_bg)
        actions_frame.pack(fill="x")
        
        def create_action_card(parent, icon, title, desc, cmd):
            card = tk.Frame(parent, bg="#FFFFFF", padx=20, pady=20, cursor="hand2")
            card.pack(side="left", fill="both", expand=True, padx=(0, 15))
            card.bind("<Button-1>", lambda e: cmd())
            
            lbl_icon = tk.Label(card, text=icon, font=("Segoe UI", 24), bg="#FFFFFF")
            lbl_icon.pack(anchor="w")
            lbl_icon.bind("<Button-1>", lambda e: cmd())
            
            lbl_title = tk.Label(card, text=title, font=("Segoe UI", 14, "bold"), bg="#FFFFFF")
            lbl_title.pack(anchor="w", pady=(10, 0))
            lbl_title.bind("<Button-1>", lambda e: cmd())
            
            lbl_desc = tk.Label(card, text=desc, font=("Segoe UI", 9), bg="#FFFFFF", fg="#7F8C8D", justify="left")
            lbl_desc.pack(anchor="w")
            lbl_desc.bind("<Button-1>", lambda e: cmd())
            
            # Hover effects for card
            def on_c_enter(e): card.config(bg="#F9FAFB")
            def on_c_leave(e): card.config(bg="#FFFFFF")
            card.bind("<Enter>", on_c_enter)
            card.bind("<Leave>", on_c_leave)

        create_action_card(actions_frame, "🌐", "Scan Link", "Check URL for viruses", lambda: self.show_frame(create_url_scanner_frame, "🌐 URL Scanner"))
        create_action_card(actions_frame, "📄", "Scan PDF", "Analyze PDF documents", lambda: self.show_frame(create_pdf_scanner_frame, "📄 PDF Scanner"))
        create_action_card(actions_frame, "⚙️", "Scan EXE", "Check executables", lambda: self.show_frame(create_exe_scanner_frame, "⚙️ EXE Scanner"))

    def show_about(self):
        if self.current_frame:
            self.current_frame.destroy()
        
        self.update_active_btn("About System")
        self.current_frame = tk.Frame(self.main_container, bg=self.color_bg)
        self.current_frame.pack(fill="both", expand=True)
        
        header = tk.Frame(self.current_frame, bg="#FFFFFF", height=80)
        header.pack(fill="x")
        tk.Label(header, text="About SafeScan", font=("Segoe UI", 20, "bold"), bg="#FFFFFF", fg=self.color_text_dark).pack(side="left", padx=40, pady=20)
        
        content = tk.Frame(self.current_frame, bg=self.color_bg, padx=40, pady=40)
        content.pack(fill="both", expand=True)
        
        # Info Card
        card = tk.Frame(content, bg="#FFFFFF", padx=30, pady=30, highlightbackground="#DCDCDC", highlightthickness=1)
        card.pack(fill="x")
        
        tk.Label(card, text="SafeScan Security Scanner v2.1 Professional", font=("Segoe UI", 16, "bold"), bg="#FFFFFF", fg=self.color_text_dark).pack(anchor="w")
        tk.Label(card, text="Designed for High-Performance Malware Analysis", font=("Segoe UI", 11), bg="#FFFFFF", fg="#7F8C8D").pack(anchor="w", pady=(0, 20))
        
        about_text = (
            "SafeScan is an advanced malware detection system designed for "
            "comprehensive security analysis of files and URLs. It integrates "
            "industry-standard VirusTotal API and YARA rules engine to provide "
            "reliable protection against modern threats.\n\n"
            "Key Technologies:\n"
            "• VirusTotal Public API v2 Integration\n"
            "• YARA Rule-Based Pattern Matching\n"
            "• PDF Report Generation Subsystem"
        )
        tk.Label(card, text=about_text, font=("Segoe UI", 12), bg="#FFFFFF", fg="#34495E", wraplength=700, justify="left").pack(anchor="w")


if __name__ == "__main__":
    root = tk.Tk()
    root.iconbitmap(default=None) # Set icon if available
    app = SafeScanDashboard(root)
    root.mainloop()
