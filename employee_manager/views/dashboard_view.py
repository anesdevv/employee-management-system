import customtkinter as ctk
import database
import os
from datetime import datetime
from PIL import Image
from i18n import i18n
from components.stat_card import StatCard

class DashboardView(ctk.CTkFrame):
    def __init__(self, parent, **kwargs):
        super().__init__(parent, fg_color="#1C1C2E", **kwargs)
        
        # Main structure grid configuration
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=0)  # Header
        self.grid_rowconfigure(1, weight=0)  # Stat Cards Frame
        self.grid_rowconfigure(2, weight=0)  # Table Header
        self.grid_rowconfigure(3, weight=1)  # Table Frame

        # 1. Header Frame
        self.header_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.header_frame.grid(row=0, column=0, padx=30, pady=(25, 15), sticky="ew")
        
        self.title_lbl = ctk.CTkLabel(
            self.header_frame,
            text=i18n.t("nav_dashboard"),
            font=("Segoe UI", 24, "bold"),
            text_color="#FFFFFF"
        )
        self.title_lbl.pack(side="left")

        # Localized Live DateTime Label
        self.datetime_lbl = ctk.CTkLabel(
            self.header_frame,
            text="",
            font=("Segoe UI", 13, "bold"),
            text_color="#1E90FF"
        )
        self.datetime_lbl.pack(side="right", pady=8)

        # 2. Stat Cards Grid Container
        self.cards_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.cards_frame.grid(row=1, column=0, padx=30, pady=10, sticky="ew")
        
        # Configure columns for 4 cards
        for col in range(4):
            self.cards_frame.grid_columnconfigure(col, weight=1, uniform="stat_cards")

        # Load premium icons for Stat Cards
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        assets_dir = os.path.join(base_dir, "assets")
        
        self.stat_icons = {}
        icon_mappings = {
            "employees": "employees_icon.png",
            "salary": "salary_icon.png",
            "departments": "departments_icon.png",
            "avatar": "avatar_icon.png"
        }
        
        for key, filename in icon_mappings.items():
            icon_path = os.path.join(assets_dir, filename)
            if os.path.exists(icon_path):
                try:
                    self.stat_icons[key] = ctk.CTkImage(
                        light_image=Image.open(icon_path),
                        dark_image=Image.open(icon_path),
                        size=(80, 80)
                    )
                except Exception as e:
                    print(f"Error loading dashboard stat card icon {filename}: {e}")
                    self.stat_icons[key] = None
            else:
                self.stat_icons[key] = None

        # Initialize Stat Cards
        self.cards = {}
        
        emp_icon = self.stat_icons.get("employees") or "👥"
        self.cards["total_employees"] = StatCard(self.cards_frame, emp_icon, i18n.t("dashboard_total_employees"), "0")
        self.cards["total_employees"].grid(row=0, column=0, padx=6, pady=5, sticky="ew")

        sal_icon = self.stat_icons.get("salary") or "📈"
        self.cards["avg_salary"] = StatCard(self.cards_frame, sal_icon, i18n.t("dashboard_avg_salary"), "0.00 DZD")
        self.cards["avg_salary"].grid(row=0, column=1, padx=6, pady=5, sticky="ew")

        dept_icon = self.stat_icons.get("departments") or "🏢"
        self.cards["total_departments"] = StatCard(self.cards_frame, dept_icon, i18n.t("dashboard_total_departments"), "0")
        self.cards["total_departments"].grid(row=0, column=2, padx=6, pady=5, sticky="ew")

        new_icon = self.stat_icons.get("avatar") or "👤"
        self.cards["newest_employee"] = StatCard(self.cards_frame, new_icon, i18n.t("dashboard_newest"), "-")
        self.cards["newest_employee"].grid(row=0, column=3, padx=6, pady=5, sticky="ew")

        # 3. Table Header Section
        self.table_lbl = ctk.CTkLabel(
            self,
            text=i18n.t("dashboard_recent_title"),
            font=("Segoe UI", 16, "bold"),
            text_color="#1E90FF"
        )
        self.table_lbl.grid(row=2, column=0, padx=35, pady=(25, 5), sticky="w")

        # 4. Table Frame
        self.table_container = ctk.CTkFrame(
            self,
            fg_color="#2A2A3E",
            border_color="#3A3A5E",
            border_width=1,
            corner_radius=10
        )
        self.table_container.grid(row=3, column=0, padx=30, pady=(5, 30), sticky="nsew")
        self.table_container.grid_columnconfigure(0, weight=1)
        self.table_container.grid_rowconfigure(0, weight=1) # holds list

        self.table_list_frame = ctk.CTkFrame(self.table_container, fg_color="transparent")
        self.table_list_frame.pack(fill="both", expand=True, padx=15, pady=15)
        
        # Load and draw data
        self.refresh()

    def refresh(self):
        """Fetches fresh data and updates translations in the view"""
        # Update current date and time
        now = datetime.now()
        if i18n.lang == "fr":
            dt_str = now.strftime("%d-%m-%Y | %H:%M")
        else:
            dt_str = now.strftime("%Y-%m-%d | %I:%M %p")
        self.datetime_lbl.configure(text=dt_str)

        # Fetch stats from db
        stats = database.get_dashboard_stats()
        
        # Formatted salary in DZD
        salary_str = f"{stats['avg_salary']:,.2f} DZD"

        # Update Stat Cards
        self.cards["total_employees"].update_values(i18n.t("dashboard_total_employees"), stats["total_employees"])
        self.cards["avg_salary"].update_values(i18n.t("dashboard_avg_salary"), salary_str)
        self.cards["total_departments"].update_values(i18n.t("dashboard_total_departments"), stats["total_departments"])
        
        # Clean up newest employee display string if default
        newest = stats["newest_employee"]
        if newest == "-":
            newest = i18n.t("emp_no_results")
        self.cards["newest_employee"].update_values(i18n.t("dashboard_newest"), newest)

        # Update static labels
        self.title_lbl.configure(text=i18n.t("nav_dashboard"))
        self.table_lbl.configure(text=i18n.t("dashboard_recent_title"))

        # Re-build Recent Hires Table
        self.draw_recent_table()

    def draw_recent_table(self):
        # Clear existing table widgets
        for widget in self.table_list_frame.winfo_children():
            widget.destroy()

        recent_hires = database.get_recent_hires(limit=5)
        
        # Grid Configuration for Table Rows
        # Cols: ID, Name, Department, Position, Salary, Hire Date
        col_widths = [1, 2, 2, 2, 2, 2] # relative sizing ratios
        for col_idx, weight in enumerate(col_widths):
            self.table_list_frame.grid_columnconfigure(col_idx, weight=weight, uniform="recent_cols")

        # 1. Draw Table Headers
        headers = [
            i18n.t("emp_col_id"),
            i18n.t("emp_col_name"),
            i18n.t("emp_col_department"),
            i18n.t("emp_col_position"),
            i18n.t("emp_col_salary"),
            i18n.t("emp_col_hire_date")
        ]

        header_bg = ctk.CTkFrame(self.table_list_frame, height=36, fg_color="#35354F", corner_radius=5)
        header_bg.grid(row=0, column=0, columnspan=6, sticky="ew", pady=(0, 6))
        header_bg.grid_propagate(False)

        # Configure columns inside header_bg to align perfectly with rows
        for col_idx, weight in enumerate(col_widths):
            header_bg.grid_columnconfigure(col_idx, weight=weight, uniform="recent_cols")

        for col_idx, text in enumerate(headers):
            lbl = ctk.CTkLabel(
                header_bg,
                text=text,
                font=("Segoe UI", 12, "bold"),
                text_color="#FFFFFF"
            )
            # Add padding and stick to left, except ID (center) and Salary (right)
            sticky = "w" if col_idx > 0 else ""
            if col_idx == 4: sticky = "e" # Salary right-aligned
            padx = 15 if sticky in ("w", "e") else 5
            lbl.grid(row=0, column=col_idx, padx=padx, sticky=sticky, pady=6)

        # 2. Draw Table Rows (Recent Hires)
        if not recent_hires:
            no_data_lbl = ctk.CTkLabel(
                self.table_list_frame,
                text=i18n.t("emp_no_results"),
                font=("Segoe UI", 13, "italic"),
                text_color="#A0A0B0"
            )
            no_data_lbl.grid(row=1, column=0, columnspan=6, pady=40)
            return

        for row_idx, emp in enumerate(recent_hires, start=1):
            bg_color = "#2A2A3E" if row_idx % 2 == 0 else "#252538"
            
            row_frame = ctk.CTkFrame(self.table_list_frame, height=38, fg_color=bg_color, corner_radius=4)
            row_frame.grid(row=row_idx, column=0, columnspan=6, sticky="ew", pady=2)
            row_frame.grid_propagate(False)
            
            for col_idx, weight in enumerate(col_widths):
                row_frame.grid_columnconfigure(col_idx, weight=weight, uniform="recent_cols")

            # Columns content
            emp_id = f"#{emp['id']}"
            name = f"{emp['first_name']} {emp['last_name']}"
            dept = emp["department_name"]
            pos = emp["position"]
            sal = f"{emp['salary']:,.2f} DZD"
            hdate = emp["hire_date"]

            col_data = [emp_id, name, dept, pos, sal, hdate]

            for col_idx, val in enumerate(col_data):
                lbl = ctk.CTkLabel(
                    row_frame,
                    text=str(val),
                    font=("Segoe UI", 12),
                    text_color="#FFFFFF" if col_idx != 0 else "#1E90FF"
                )
                
                sticky = "w" if col_idx > 0 else ""
                if col_idx == 4: sticky = "e" # salary right-aligned
                padx = 15 if sticky in ("w", "e") else 5
                
                lbl.grid(row=0, column=col_idx, padx=padx, sticky=sticky, pady=6)
