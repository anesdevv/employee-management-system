import customtkinter as ctk
import os
import webbrowser
from PIL import Image
from i18n import i18n

class AboutView(ctk.CTkFrame):
    def __init__(self, parent, **kwargs):
        super().__init__(parent, fg_color="#1C1C2E", **kwargs)
        
        # Main structure grid configuration
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=0)  # Header
        self.grid_rowconfigure(1, weight=1)  # Card Container
        
        # 1. Header Frame
        self.header_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.header_frame.grid(row=0, column=0, padx=30, pady=(25, 15), sticky="ew")
        
        self.title_lbl = ctk.CTkLabel(
            self.header_frame,
            text=i18n.t("nav_about"),
            font=("Segoe UI", 24, "bold"),
            text_color="#FFFFFF"
        )
        self.title_lbl.pack(side="left")

        # 2. Main Card Container (Glassmorphic dark card)
        self.card = ctk.CTkFrame(
            self,
            fg_color="#2A2A3E",
            border_color="#3A3A5E",
            border_width=1,
            corner_radius=15
        )
        self.card.grid(row=1, column=0, padx=40, pady=(10, 40), sticky="nsew")
        
        # Center elements within the card
        self.card.grid_columnconfigure(0, weight=1)
        self.card.grid_rowconfigure((0, 1, 2, 3, 4, 5, 6, 7), weight=0)
        
        # Logo Loading
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        logo_path = os.path.join(base_dir, "assets", "logo.png")
        self.logo_image = None
        if os.path.exists(logo_path):
            try:
                self.logo_image = ctk.CTkImage(
                    light_image=Image.open(logo_path),
                    dark_image=Image.open(logo_path),
                    size=(180, 180)
                )
            except Exception as e:
                print(f"Error loading logo in AboutView: {e}")

        # Logo Widget
        if self.logo_image:
            self.logo_widget = ctk.CTkLabel(self.card, image=self.logo_image, text="")
            self.logo_widget.grid(row=0, column=0, pady=(30, 15))

        # Card Title
        self.card_title = ctk.CTkLabel(
            self.card,
            text=i18n.t("about_title"),
            font=("Segoe UI", 20, "bold"),
            text_color="#1E90FF"
        )
        self.card_title.grid(row=1, column=0, pady=(0, 10))

        # Description Label
        self.desc_label = ctk.CTkLabel(
            self.card,
            text=i18n.t("about_desc"),
            font=("Segoe UI", 13),
            text_color="#A0A0B0",
            wraplength=550,
            justify="center"
        )
        self.desc_label.grid(row=2, column=0, padx=30, pady=(0, 20))

        # Divider
        self.divider = ctk.CTkFrame(self.card, height=1, fg_color="#3A3A5E")
        self.divider.grid(row=3, column=0, padx=50, pady=(0, 20), sticky="ew")

        # Info Box (Grid within card)
        self.info_box = ctk.CTkFrame(self.card, fg_color="#1C1C2E", corner_radius=10, border_width=1, border_color="#3A3A5E")
        self.info_box.grid(row=4, column=0, padx=40, pady=(0, 25), sticky="n")
        self.info_box.grid_columnconfigure((0, 1), weight=0, minsize=180)
        self.info_box.grid_rowconfigure((0, 1), weight=0)

        # Version
        self.version_header = ctk.CTkLabel(self.info_box, text=f"• {i18n.t('about_version')}", font=("Segoe UI", 12, "bold"), text_color="#A0A0B0")
        self.version_header.grid(row=0, column=0, padx=15, pady=8, sticky="w")
        self.version_val = ctk.CTkLabel(self.info_box, text="v1.0.0 (Premium Enterprise)", font=("Segoe UI", 12, "bold"), text_color="#FFFFFF")
        self.version_val.grid(row=0, column=1, padx=15, pady=8, sticky="e")

        # Creator
        self.creator_header = ctk.CTkLabel(self.info_box, text=f"• {i18n.t('about_creator')}", font=("Segoe UI", 12, "bold"), text_color="#A0A0B0")
        self.creator_header.grid(row=1, column=0, padx=15, pady=8, sticky="w")
        self.creator_val = ctk.CTkLabel(self.info_box, text="SEBAI ANES", font=("Segoe UI", 12, "bold"), text_color="#1E90FF")
        self.creator_val.grid(row=1, column=1, padx=15, pady=8, sticky="e")

        # Socials Header
        self.socials_title = ctk.CTkLabel(
            self.card,
            text=i18n.t("about_socials"),
            font=("Segoe UI", 14, "bold"),
            text_color="#FFFFFF"
        )
        self.socials_title.grid(row=5, column=0, pady=(0, 10))

        # Socials Button Bar
        self.socials_frame = ctk.CTkFrame(self.card, fg_color="transparent")
        self.socials_frame.grid(row=6, column=0, pady=(0, 30))

        # Instagram Button
        self.instagram_btn = ctk.CTkButton(
            self.socials_frame,
            text=f"  {i18n.t('about_instagram')}",
            fg_color="#E1306C",
            hover_color="#B11D4F",
            text_color="#FFFFFF",
            corner_radius=8,
            height=38,
            font=("Segoe UI", 12, "bold"),
            command=self.open_instagram
        )
        self.instagram_btn.pack(side="left", padx=10)

        # GitHub Button
        self.github_btn = ctk.CTkButton(
            self.socials_frame,
            text=f"  {i18n.t('about_github')}",
            fg_color="#24292E",
            hover_color="#161B1D",
            text_color="#FFFFFF",
            corner_radius=8,
            height=38,
            font=("Segoe UI", 12, "bold"),
            command=self.open_github
        )
        self.github_btn.pack(side="left", padx=10)

        # Initial translation setup
        self.refresh()

    def open_instagram(self):
        try:
            webbrowser.open("https://www.instagram.com/sebaianes/")
        except Exception as e:
            print(f"Error opening Instagram: {e}")

    def open_github(self):
        try:
            webbrowser.open("https://github.com/anesdevv")
        except Exception as e:
            print(f"Error opening GitHub: {e}")

    def refresh(self):
        """Forces runtime language translation re-rendering"""
        self.title_lbl.configure(text=i18n.t("nav_about"))
        self.card_title.configure(text=i18n.t("about_title"))
        self.desc_label.configure(text=i18n.t("about_desc"))
        self.version_header.configure(text=f"• {i18n.t('about_version')}")
        self.creator_header.configure(text=f"• {i18n.t('about_creator')}")
        self.socials_title.configure(text=i18n.t("about_socials"))
        self.instagram_btn.configure(text=f"📸  {i18n.t('about_instagram')}")
        self.github_btn.configure(text=f"💻  {i18n.t('about_github')}")
