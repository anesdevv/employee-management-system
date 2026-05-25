import customtkinter as ctk
import os
from PIL import Image
from i18n import i18n

class Sidebar(ctk.CTkFrame):
    def __init__(self, parent, active_view, nav_callback, logout_callback, lang_callback, **kwargs):
        """
        - active_view: string representing the current view ("dashboard", "employees", "departments", "about")
        - nav_callback: function called when a nav button is clicked (takes view string)
        - logout_callback: function called when logout is clicked
        - lang_callback: function called when language is switched
        """
        super().__init__(
            parent, 
            width=220, 
            corner_radius=0, 
            fg_color="#2A2A3E", 
            border_color="#1C1C2E", 
            border_width=0,
            **kwargs
        )
        
        self.active_view = active_view
        self.nav_callback = nav_callback
        self.logout_callback = logout_callback
        self.lang_callback = lang_callback
        
        # Prevent automatic shrinking of sidebar
        self.grid_propagate(False)
        
        # Configure layout rows (logo, nav list, spacer/weight, user info, language, logout)
        self.grid_rowconfigure((0, 1, 2, 3, 4, 5), weight=0)
        self.grid_rowconfigure(6, weight=1)  # spacer row (empty)
        self.grid_rowconfigure((7, 8, 9), weight=0)
        self.grid_columnconfigure(0, weight=1)

        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        assets_dir = os.path.join(base_dir, "assets")

        # 1. Load Premium Navigation and Utility Icons
        self.nav_icons = {}
        icon_names = ["dashboard", "employees", "departments", "about", "avatar"]
        for name in icon_names:
            icon_path = os.path.join(assets_dir, f"{name}_icon.png")
            if os.path.exists(icon_path):
                try:
                    # Make nav icons 40x40, avatar 46x46 for maximum visual fidelity
                    icon_size = (46, 46) if name == "avatar" else (40, 40)
                    self.nav_icons[name] = ctk.CTkImage(
                        light_image=Image.open(icon_path),
                        dark_image=Image.open(icon_path),
                        size=icon_size
                    )
                except Exception as e:
                    print(f"Error loading icon '{name}_icon.png': {e}")
                    self.nav_icons[name] = None
            else:
                self.nav_icons[name] = None

        # Load Logo image (increased from 64x64 to 80x80)
        logo_path = os.path.join(assets_dir, "logo.png")
        self.logo_image = None
        if os.path.exists(logo_path):
            try:
                self.logo_image = ctk.CTkImage(
                    light_image=Image.open(logo_path),
                    dark_image=Image.open(logo_path),
                    size=(80, 80)
                )



            except Exception as e:
                print(f"Error loading logo image: {e}")

        # Header Frame
        self.logo_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.logo_frame.grid(row=0, column=0, padx=15, pady=(25, 20), sticky="ew")
        self.logo_frame.grid_columnconfigure(1, weight=1)

        if self.logo_image:
            self.logo_icon = ctk.CTkLabel(self.logo_frame, image=self.logo_image, text="")
            self.logo_icon.grid(row=0, column=0, padx=(0, 10))
        
        self.logo_text = ctk.CTkLabel(
            self.logo_frame,
            text=i18n.t("app_name"),
            font=("Segoe UI", 16, "bold"),
            text_color="#1E90FF",
            wraplength=130,
            justify="left"
        )
        self.logo_text.grid(row=0, column=1, sticky="w")

        # Separator line
        self.separator = ctk.CTkFrame(self, height=1, fg_color="#3A3A5E")
        self.separator.grid(row=1, column=0, padx=15, pady=(0, 15), sticky="ew")

        # 2. Navigation Section (incorporating beautiful premium PNG icons)
        self.nav_buttons = {}
        self.create_nav_button("dashboard", i18n.t("nav_dashboard"), self.nav_icons.get("dashboard"), row=2)
        self.create_nav_button("employees", i18n.t("nav_employees"), self.nav_icons.get("employees"), row=3)
        self.create_nav_button("departments", i18n.t("nav_departments"), self.nav_icons.get("departments"), row=4)
        self.create_nav_button("about", i18n.t("nav_about"), self.nav_icons.get("about"), row=5)

        # 3. Bottom Section - User Profile
        self.user_card = ctk.CTkFrame(self, fg_color="#35354F", corner_radius=10, height=64)
        self.user_card.grid(row=7, column=0, padx=15, pady=(10, 10), sticky="ew")
        self.user_card.grid_propagate(False)
        self.user_card.grid_columnconfigure(1, weight=1)
        self.user_card.grid_rowconfigure((0, 1), weight=1)
        
        avatar_img = self.nav_icons.get("avatar")
        if avatar_img:
            self.user_avatar_label = ctk.CTkLabel(self.user_card, image=avatar_img, text="")
        else:
            self.user_avatar_label = ctk.CTkLabel(self.user_card, text="👤", font=("Segoe UI", 18), text_color="#1E90FF")
        self.user_avatar_label.grid(row=0, column=0, rowspan=2, padx=10)
        
        self.user_name_lbl = ctk.CTkLabel(self.user_card, text="Administrator", font=("Segoe UI", 12, "bold"), text_color="#FFFFFF")
        self.user_name_lbl.grid(row=0, column=1, sticky="sw")
        
        self.user_role_lbl = ctk.CTkLabel(self.user_card, text="admin", font=("Segoe UI", 10), text_color="#A0A0B0")
        self.user_role_lbl.grid(row=1, column=1, sticky="nw")

        # 4. Bottom Section - Language Toggle
        lang_text = "🇫🇷 FR" if i18n.lang == "fr" else "🇬🇧 EN"
        self.lang_btn = ctk.CTkButton(
            self,
            text=lang_text,
            fg_color="#35354F",
            hover_color="#4F4F7F",
            text_color="#FFFFFF",
            corner_radius=20,
            height=32,
            font=("Segoe UI", 12, "bold"),
            command=self.toggle_language
        )
        self.lang_btn.grid(row=8, column=0, padx=15, pady=5, sticky="ew")

        # 5. Bottom Section - Logout Button
        self.logout_btn = ctk.CTkButton(
            self,
            text=i18n.t("nav_logout"),
            fg_color="#FF4D4D",
            hover_color="#FF6666",
            text_color="#FFFFFF",
            corner_radius=10,
            height=35,
            font=("Segoe UI", 12, "bold"),
            command=self.logout_callback
        )
        self.logout_btn.grid(row=9, column=0, padx=15, pady=(5, 20), sticky="ew")

    def create_nav_button(self, name, label_text, icon, row):
        is_active = (name == self.active_view)
        bg = "#1E90FF" if is_active else "transparent"
        hover = "#1E70DF" if is_active else "#35354F"
        txt_color = "#FFFFFF" if is_active else "#A0A0B0"
        
        btn = ctk.CTkButton(
            self,
            text=f"  {label_text}",
            image=icon,
            compound="left",
            font=("Segoe UI", 13, "bold" if is_active else "normal"),
            anchor="w",
            fg_color=bg,
            hover_color=hover,
            text_color=txt_color,
            corner_radius=8,
            height=60,
            command=lambda: self.nav_callback(name)
        )



        btn.grid(row=row, column=0, padx=12, pady=4, sticky="ew")
        self.nav_buttons[name] = btn

    def toggle_language(self):
        new_lang = "en" if i18n.lang == "fr" else "fr"
        i18n.load(new_lang)
        
        # Update text of lang toggle button immediately
        lang_text = "🇫🇷 FR" if new_lang == "fr" else "🇬🇧 EN"
        self.lang_btn.configure(text=lang_text)
        
        # Trigger full interface reload
        if self.lang_callback:
            self.lang_callback()

    def refresh_translations(self):
        """Re-render labels and buttons on language switch"""
        self.logo_text.configure(text=i18n.t("app_name"))
        self.nav_buttons["dashboard"].configure(text=f"  {i18n.t('nav_dashboard')}")
        self.nav_buttons["employees"].configure(text=f"  {i18n.t('nav_employees')}")
        self.nav_buttons["departments"].configure(text=f"  {i18n.t('nav_departments')}")
        self.nav_buttons["about"].configure(text=f"  {i18n.t('nav_about')}")
        self.logout_btn.configure(text=i18n.t("nav_logout"))
