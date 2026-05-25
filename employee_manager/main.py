import customtkinter as ctk
import os
import time
from PIL import Image
from i18n import i18n
import database

# View imports
from views.login_view import LoginView
from views.dashboard_view import DashboardView
from views.employees_view import EmployeesView
from views.departments_view import DepartmentsView
from views.about_view import AboutView


# Component imports
from components.sidebar import Sidebar

class EmployeeManagerApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # 1. Main Window Settings
        self.title(i18n.t("app_name"))
        
        # Query monitor screen dimensions dynamically for perfect multi-resolution compatibility
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        
        # Set starting window size (max out at 1120x720, or scale to 90% of screen size if smaller)
        width = min(1120, int(screen_width * 0.9))
        height = min(720, int(screen_height * 0.88))
        
        # Center the window on the screen at startup
        x = (screen_width - width) // 2
        y = (screen_height - height) // 2
        
        self.geometry(f"{width}x{height}+{x}+{y}")
        self.minsize(800, 520)  # Lowered minsize limits to fit perfectly on low-res screens/projectors
        self.configure(fg_color="#1C1C2E")

        # Set default color theme
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")  # fallback blue theme

        # Initialize database tables
        database.init_db()

        # Application State
        self.is_authenticated = False
        self.active_view_name = "dashboard"

        # Frame holders
        self.loading_frame = None
        self.login_view = None
        
        # Shell container frame for authenticated state
        self.shell_frame = None
        self.sidebar_widget = None
        self.content_container = None
        self.active_content_view = None
        
        # View references for caching
        self.views_cache = {}

        # First, display Loading Screen
        self.show_loading_screen()

    # ==========================================
    # 1. Loading Screen Section
    # ==========================================
    def show_loading_screen(self):
        self.loading_frame = ctk.CTkFrame(self, fg_color="#1C1C2E")
        self.loading_frame.pack(fill="both", expand=True)

        # Main Logo
        base_dir = os.path.dirname(os.path.abspath(__file__))
        logo_path = os.path.join(base_dir, "assets", "logo.png")
        self.loading_logo_img = None
        if os.path.exists(logo_path):
            try:
                self.loading_logo_img = ctk.CTkImage(
                    light_image=Image.open(logo_path),
                    dark_image=Image.open(logo_path),
                    size=(120, 120)
                )
            except Exception as e:
                print(f"Error loading logo in Loading Screen: {e}")

        # Centered Content Container
        center_container = ctk.CTkFrame(self.loading_frame, fg_color="transparent")
        center_container.place(relx=0.5, rely=0.5, anchor="center")

        if self.loading_logo_img:
            self.logo_lbl = ctk.CTkLabel(center_container, image=self.loading_logo_img, text="")
            self.logo_lbl.pack(pady=15)

        self.title_lbl = ctk.CTkLabel(
            center_container,
            text=i18n.t("app_name"),
            font=("Segoe UI", 28, "bold"),
            text_color="#FFFFFF"
        )
        self.title_lbl.pack(pady=5)

        self.subtitle_lbl = ctk.CTkLabel(
            center_container,
            text="Projet Académique — Academic Project",
            font=("Segoe UI", 12, "italic"),
            text_color="#A0A0B0"
        )
        self.subtitle_lbl.pack(pady=(0, 25))

        # Progress bar
        self.progress_bar = ctk.CTkProgressBar(
            center_container,
            width=280,
            height=8,
            fg_color="#2A2A3E",
            progress_color="#1E90FF",
            corner_radius=4
        )
        self.progress_bar.pack(pady=10)
        self.progress_bar.set(0)

        # Trigger loader sequence
        self.after(500, self.animate_loading)

    def animate_loading(self):
        # Fake loading progress over 2.0 seconds
        for i in range(101):
            self.progress_bar.set(i / 100.0)
            self.update_idletasks()
            time.sleep(0.02)
        
        # Smooth transition into login view
        self.fade_to_login()

    def fade_to_login(self):
        # Destroy loading frame
        if self.loading_frame:
            self.loading_frame.destroy()
            self.loading_frame = None

        # Display Login View
        self.show_login_view()

    # ==========================================
    # 2. Login & Shell Switcher Section
    # ==========================================
    def show_login_view(self):
        # Initialize and pack Login View
        self.login_view = LoginView(
            parent=self,
            on_login_success=self.handle_login_success,
            lang_callback=self.refresh_login_title
        )
        self.login_view.pack(fill="both", expand=True)

    def refresh_login_title(self):
        self.title(i18n.t("app_name"))

    def handle_login_success(self):
        # Logged in successfully
        self.is_authenticated = True
        
        # Destroy login view
        if self.login_view:
            self.login_view.destroy()
            self.login_view = None

        # Render Dashboard Shell
        self.show_app_shell()

    # ==========================================
    # 3. Authenticated App Shell Section
    # ==========================================
    def show_app_shell(self):
        # Update Window Title
        self.title(i18n.t("app_name"))

        # Setup main parent grid for authenticated shell
        # Column 0: Sidebar (220px), Column 1: Content Area (fill)
        self.shell_frame = ctk.CTkFrame(self, fg_color="#1C1C2E")
        self.shell_frame.pack(fill="both", expand=True)
        
        self.shell_frame.grid_columnconfigure(0, weight=0, minsize=220)
        self.shell_frame.grid_columnconfigure(1, weight=1)
        self.shell_frame.grid_rowconfigure(0, weight=1)

        # 1. Instantiate Sidebar
        self.sidebar_widget = Sidebar(
            parent=self.shell_frame,
            active_view=self.active_view_name,
            nav_callback=self.navigate_to_view,
            logout_callback=self.handle_logout,
            lang_callback=self.refresh_views
        )
        self.sidebar_widget.grid(row=0, column=0, sticky="nsew")

        # 2. Instantiate Content area frame
        self.content_container = ctk.CTkFrame(self.shell_frame, fg_color="#1C1C2E")
        self.content_container.grid(row=0, column=1, sticky="nsew")
        self.content_container.grid_rowconfigure(0, weight=1)
        self.content_container.grid_columnconfigure(0, weight=1)

        # Navigate to default view (Dashboard)
        self.navigate_to_view("dashboard")

    def navigate_to_view(self, view_name):
        self.active_view_name = view_name
        
        # Check active button style inside sidebar
        if self.sidebar_widget:
            for name, btn in self.sidebar_widget.nav_buttons.items():
                if name == view_name:
                    btn.configure(fg_color="#1E90FF", hover_color="#1E70DF", text_color="#FFFFFF", font=("Segoe UI", 13, "bold"))
                else:
                    btn.configure(fg_color="transparent", hover_color="#35354F", text_color="#A0A0B0", font=("Segoe UI", 13, "normal"))

        # Unpack active content view
        if self.active_content_view:
            self.active_content_view.grid_forget()

        # Load/Create view from cache
        if view_name in self.views_cache:
            self.active_content_view = self.views_cache[view_name]
        else:
            if view_name == "dashboard":
                view = DashboardView(self.content_container)
            elif view_name == "employees":
                view = EmployeesView(self.content_container)
            elif view_name == "departments":
                view = DepartmentsView(self.content_container)
            elif view_name == "about":
                view = AboutView(self.content_container)
            else:
                return
            
            self.views_cache[view_name] = view
            self.active_content_view = view


        # Draw content view and trigger refresh to pull database updates
        self.active_content_view.grid(row=0, column=0, sticky="nsew")
        self.active_content_view.refresh()

    def refresh_views(self):
        """Forces runtime language translation re-rendering on all views"""
        self.title(i18n.t("app_name"))

        # Refresh Sidebar translations
        if self.sidebar_widget:
            self.sidebar_widget.refresh_translations()

        # Refresh currently cached views to keep their language updated
        for cached_view in self.views_cache.values():
            cached_view.refresh()

    def handle_logout(self):
        # Reset state
        self.is_authenticated = False
        self.active_view_name = "dashboard"
        
        # Clear views cache
        self.views_cache.clear()
        self.active_content_view = None

        # Destroy application shell
        if self.shell_frame:
            self.shell_frame.destroy()
            self.shell_frame = None

        # Return to Login View
        self.show_login_view()


if __name__ == "__main__":
    app = EmployeeManagerApp()
    app.mainloop()
