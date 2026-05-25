import customtkinter as ctk
import time
from i18n import i18n
import auth

class LoginView(ctk.CTkFrame):
    def __init__(self, parent, on_login_success, lang_callback, **kwargs):
        """
        - on_login_success: callback called when the admin successfully logs in
        - lang_callback: callback to reload translation strings throughout the shell
        """
        super().__init__(parent, fg_color="#1C1C2E", **kwargs)
        
        self.on_login_success = on_login_success
        self.lang_callback = lang_callback
        
        # Grid layout for centering
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # 1. Top-Right Language Toggle
        self.top_bar = ctk.CTkFrame(self, fg_color="transparent")
        self.top_bar.place(relx=0.98, rely=0.02, anchor="ne")

        lang_text = "🇫🇷 FR" if i18n.lang == "fr" else "🇬🇧 EN"
        self.lang_btn = ctk.CTkButton(
            self.top_bar,
            text=lang_text,
            fg_color="#2A2A3E",
            hover_color="#3A3A5E",
            text_color="#FFFFFF",
            corner_radius=15,
            width=80,
            height=30,
            font=("Segoe UI", 11, "bold"),
            command=self.toggle_language
        )
        self.lang_btn.pack()

        # 2. Centered Login Card
        self.login_card = ctk.CTkFrame(
            self,
            width=380,
            height=400,
            corner_radius=15,
            fg_color="#2A2A3E",
            border_color="#3A3A5E",
            border_width=1
        )
        self.login_card.place(relx=0.5, rely=0.5, anchor="center")
        self.login_card.grid_propagate(False)
        
        # Configure card layout
        self.login_card.grid_columnconfigure(0, weight=1)
        self.login_card.grid_rowconfigure((0, 1, 2, 3, 4, 5, 6), weight=1)

        # Header Title
        self.title_lbl = ctk.CTkLabel(
            self.login_card,
            text=i18n.t("login_title"),
            font=("Segoe UI", 24, "bold"),
            text_color="#1E90FF"
        )
        self.title_lbl.grid(row=0, column=0, pady=(20, 10))

        # Username Input Section
        self.user_frame = ctk.CTkFrame(self.login_card, fg_color="transparent")
        self.user_frame.grid(row=1, column=0, padx=40, sticky="ew")
        
        self.username_lbl = ctk.CTkLabel(
            self.user_frame,
            text=i18n.t("login_username"),
            font=("Segoe UI", 12),
            text_color="#A0A0B0"
        )
        self.username_lbl.pack(anchor="w")
        
        self.username_entry = ctk.CTkEntry(
            self.user_frame,
            fg_color="#1C1C2E",
            border_color="#3A3A5E",
            text_color="#FFFFFF",
            corner_radius=10,
            height=36,
            placeholder_text="admin"
        )
        self.username_entry.pack(fill="x", pady=(2, 0))

        # Password Input Section
        self.pass_frame = ctk.CTkFrame(self.login_card, fg_color="transparent")
        self.pass_frame.grid(row=2, column=0, padx=40, sticky="ew")
        
        self.password_lbl = ctk.CTkLabel(
            self.pass_frame,
            text=i18n.t("login_password"),
            font=("Segoe UI", 12),
            text_color="#A0A0B0"
        )
        self.password_lbl.pack(anchor="w")
        
        self.password_entry = ctk.CTkEntry(
            self.pass_frame,
            show="*",
            fg_color="#1C1C2E",
            border_color="#3A3A5E",
            text_color="#FFFFFF",
            corner_radius=10,
            height=36,
            placeholder_text="••••••••"
        )
        self.password_entry.pack(fill="x", pady=(2, 0))
        
        # Error text (hidden initially)
        self.error_lbl = ctk.CTkLabel(
            self.login_card,
            text="",
            font=("Segoe UI", 11, "bold"),
            text_color="#FF4D4D"
        )
        self.error_lbl.grid(row=3, column=0, pady=5)

        # Login button
        self.login_btn = ctk.CTkButton(
            self.login_card,
            text=i18n.t("login_button"),
            fg_color="#1E90FF",
            hover_color="#1E70DF",
            text_color="#FFFFFF",
            font=("Segoe UI", 14, "bold"),
            corner_radius=10,
            height=40,
            command=self.perform_login
        )
        self.login_btn.grid(row=4, column=0, padx=40, pady=(0, 20), sticky="ew")

        # Bind Enter key to perform login
        self.username_entry.bind("<Return>", lambda e: self.perform_login())
        self.password_entry.bind("<Return>", lambda e: self.perform_login())

        # Set default focus to username
        self.username_entry.focus_set()

    def toggle_language(self):
        new_lang = "en" if i18n.lang == "fr" else "fr"
        i18n.load(new_lang)
        
        # Update text of lang toggle button immediately
        lang_text = "🇫🇷 FR" if new_lang == "fr" else "🇬🇧 EN"
        self.lang_btn.configure(text=lang_text)
        
        # Trigger parent frame to reload translations
        self.refresh_translations()
        if self.lang_callback:
            self.lang_callback()

    def refresh_translations(self):
        self.title_lbl.configure(text=i18n.t("login_title"))
        self.username_lbl.configure(text=i18n.t("login_username"))
        self.password_lbl.configure(text=i18n.t("login_password"))
        self.login_btn.configure(text=i18n.t("login_button"))
        if self.error_lbl.cget("text") != "":
            self.error_lbl.configure(text=i18n.t("login_error"))

    def perform_login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        
        if auth.verify_credentials(username, password):
            self.error_lbl.configure(text="")
            self.on_login_success()
        else:
            self.error_lbl.configure(text=i18n.t("login_error"))
            self.shake_card()

    def shake_card(self):
        """Perform a premium shaking animation on wrong login info"""
        original_x = 0.5
        # Quick oscillating screen adjustments
        offsets = [0.015, -0.015, 0.012, -0.012, 0.008, -0.008, 0.005, -0.005, 0]
        for offset in offsets:
            self.login_card.place_configure(relx=original_x + offset)
            self.update()
            time.sleep(0.035)
