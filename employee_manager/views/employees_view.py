import customtkinter as ctk
import os
from PIL import Image
from i18n import i18n
import database
import pdf_export
from components.employee_modal import EmployeeModal
from components.confirm_dialog import ConfirmDialog

class EmployeesView(ctk.CTkFrame):
    def __init__(self, parent, **kwargs):
        super().__init__(parent, fg_color="#1C1C2E", **kwargs)

        # Main structure configuration
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=0)  # Header + Actions Toolbar
        self.grid_rowconfigure(1, weight=0)  # Filters Bar
        self.grid_rowconfigure(2, weight=1)  # Table Container Frame

        # Load avatar placeholder
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        avatar_path = os.path.join(base_dir, "assets", "default_avatar.png")
        self.default_avatar = None
        if os.path.exists(avatar_path):
            try:
                self.default_avatar = ctk.CTkImage(
                    light_image=Image.open(avatar_path),
                    dark_image=Image.open(avatar_path),
                    size=(28, 28)
                )
            except Exception as e:
                print(f"Error loading avatar image: {e}")

        # State tracking for active filters
        self.current_filters = {
            "search": "",
            "department_id": "All",
            "salary_min": "",
            "salary_max": ""
        }

        # 1. Header & Primary Action Toolbar
        self.header_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.header_frame.grid(row=0, column=0, padx=30, pady=(25, 10), sticky="ew")

        self.title_lbl = ctk.CTkLabel(
            self.header_frame,
            text=i18n.t("nav_employees"),
            font=("Segoe UI", 24, "bold"),
            text_color="#FFFFFF"
        )
        self.title_lbl.pack(side="left")

        # Toolbar Actions (Add, Export)
        self.toolbar = ctk.CTkFrame(self.header_frame, fg_color="transparent")
        self.toolbar.pack(side="right")

        self.add_btn = ctk.CTkButton(
            self.toolbar,
            text=f"➕  {i18n.t('emp_add')}",
            fg_color="#1E90FF",
            hover_color="#1E70DF",
            text_color="#FFFFFF",
            corner_radius=10,
            height=35,
            font=("Segoe UI", 12, "bold"),
            command=self.open_add_modal
        )
        self.add_btn.pack(side="left", padx=5)

        self.pdf_btn = ctk.CTkButton(
            self.toolbar,
            text=f"📄  {i18n.t('emp_export_pdf')}",
            fg_color="#3A3A5E",
            hover_color="#4F4F7F",
            text_color="#FFFFFF",
            corner_radius=10,
            height=35,
            font=("Segoe UI", 12, "bold"),
            command=self.export_pdf
        )
        self.pdf_btn.pack(side="left", padx=5)

        # 2. Filters Bar Frame
        self.filters_frame = ctk.CTkFrame(self, fg_color="#2A2A3E", corner_radius=10, height=65)
        self.filters_frame.grid(row=1, column=0, padx=30, pady=10, sticky="ew")
        self.filters_frame.grid_propagate(False)

        # Filters Grid Configuration
        self.filters_frame.grid_rowconfigure(0, weight=1)
        self.filters_frame.grid_columnconfigure(0, weight=3) # Search Input
        self.filters_frame.grid_columnconfigure(1, weight=2) # Dept
        self.filters_frame.grid_columnconfigure(2, weight=1) # Min Salary
        self.filters_frame.grid_columnconfigure(3, weight=1) # Max Salary
        self.filters_frame.grid_columnconfigure(4, weight=1) # Clear Button

        # Search Entry
        self.search_entry = ctk.CTkEntry(
            self.filters_frame,
            placeholder_text=i18n.t("emp_search_placeholder"),
            fg_color="#1C1C2E",
            border_color="#3A3A5E",
            text_color="#FFFFFF",
            corner_radius=10,
            height=32
        )
        self.search_entry.grid(row=0, column=0, padx=10, pady=15, sticky="ew")
        self.search_entry.bind("<KeyRelease>", self.on_filter_changed)

        # Department Dropdown (populates dynamically in refresh)
        self.dept_var = ctk.StringVar()
        self.dept_dropdown = ctk.CTkOptionMenu(
            self.filters_frame,
            variable=self.dept_var,
            values=[],
            fg_color="#1C1C2E",
            button_color="#1E90FF",
            button_hover_color="#1E70DF",
            dropdown_fg_color="#2A2A3E",
            dropdown_hover_color="#35354F",
            text_color="#FFFFFF",
            corner_radius=10,
            height=32,
            command=self.on_dept_selected
        )
        self.dept_dropdown.grid(row=0, column=1, padx=5, pady=15, sticky="ew")

        # Salary Min Entry
        self.min_salary_entry = ctk.CTkEntry(
            self.filters_frame,
            placeholder_text=i18n.t("emp_filter_salary_min"),
            fg_color="#1C1C2E",
            border_color="#3A3A5E",
            text_color="#FFFFFF",
            corner_radius=10,
            height=32
        )
        self.min_salary_entry.grid(row=0, column=2, padx=5, pady=15, sticky="ew")
        self.min_salary_entry.bind("<KeyRelease>", self.on_filter_changed)

        # Salary Max Entry
        self.max_salary_entry = ctk.CTkEntry(
            self.filters_frame,
            placeholder_text=i18n.t("emp_filter_salary_max"),
            fg_color="#1C1C2E",
            border_color="#3A3A5E",
            text_color="#FFFFFF",
            corner_radius=10,
            height=32
        )
        self.max_salary_entry.grid(row=0, column=3, padx=5, pady=15, sticky="ew")
        self.max_salary_entry.bind("<KeyRelease>", self.on_filter_changed)

        # Clear Filters Button
        self.clear_btn = ctk.CTkButton(
            self.filters_frame,
            text=i18n.t("emp_clear_filters"),
            fg_color="#FF4D4D",
            hover_color="#FF6666",
            text_color="#FFFFFF",
            corner_radius=10,
            height=32,
            font=("Segoe UI", 11, "bold"),
            command=self.clear_filters
        )
        self.clear_btn.grid(row=0, column=4, padx=10, pady=15, sticky="ew")

        # 3. Table Container Frame
        self.table_container = ctk.CTkFrame(
            self,
            fg_color="#2A2A3E",
            border_color="#3A3A5E",
            border_width=1,
            corner_radius=10
        )
        self.table_container.grid(row=2, column=0, padx=30, pady=(10, 30), sticky="nsew")
        self.table_container.grid_columnconfigure(0, weight=1)
        self.table_container.grid_rowconfigure(1, weight=1) # holds list

        # Fixed Header inside Table Container
        self.table_header_row = ctk.CTkFrame(self.table_container, height=40, fg_color="#35354F", corner_radius=0)
        self.table_header_row.grid(row=0, column=0, sticky="ew", padx=(1, 17), pady=1)
        self.table_header_row.grid_propagate(False)

        # Scrollable Employee Row List
        self.table_scroll_frame = ctk.CTkScrollableFrame(
            self.table_container,
            fg_color="transparent",
            corner_radius=0
        )
        self.table_scroll_frame.grid(row=1, column=0, sticky="nsew", padx=1, pady=(0, 1))

        # Setup Table Grid Weights
        # Columns: ID(1), Avatar(1), Full Name(3), Department(2), Position(2), Salary(2), Hire Date(2), Actions(2)
        self.col_weights = [1, 1, 3, 2, 2, 2, 2, 2]
        
        for col_idx, weight in enumerate(self.col_weights):
            self.table_header_row.grid_columnconfigure(col_idx, weight=weight, uniform="table_cols")
            self.table_scroll_frame.grid_columnconfigure(col_idx, weight=weight, uniform="table_cols")

        # Load initial view data
        self.refresh()

    def refresh(self):
        """Fetches departments, resets text layouts, and updates active records"""
        # 1. Update text translations
        self.title_lbl.configure(text=i18n.t("nav_employees"))
        self.add_btn.configure(text=f"➕  {i18n.t('emp_add')}")
        self.pdf_btn.configure(text=f"📄  {i18n.t('emp_export_pdf')}")
        self.clear_btn.configure(text=i18n.t("emp_clear_filters"))
        
        self.search_entry.configure(placeholder_text=i18n.t("emp_search_placeholder"))
        self.min_salary_entry.configure(placeholder_text=i18n.t("emp_filter_salary_min"))
        self.max_salary_entry.configure(placeholder_text=i18n.t("emp_filter_salary_max"))

        # 2. Re-populate department options
        depts = database.get_departments()
        self.dept_map = {d["name"]: d["id"] for d in depts}
        
        # Translate 'All' label
        self.all_depts_text = "Tous les départements" if i18n.lang == "fr" else "All Departments"
        dept_options = [self.all_depts_text] + [d["name"] for d in depts]
        
        self.dept_dropdown.configure(values=dept_options)
        
        # Keep dropdown selected value aligned with current filter
        current_dept_id = self.current_filters["department_id"]
        if current_dept_id == "All":
            self.dept_var.set(self.all_depts_text)
        else:
            # Match ID back to name
            found = False
            for name, did in self.dept_map.items():
                if did == current_dept_id:
                    self.dept_var.set(name)
                    found = True
                    break
            if not found:
                self.dept_var.set(self.all_depts_text)
                self.current_filters["department_id"] = "All"

        # 3. Draw Table Headers
        self.draw_table_headers()

        # 4. Fetch and render list
        self.draw_employee_list()

    def draw_table_headers(self):
        # Clear header row widgets
        for widget in self.table_header_row.winfo_children():
            widget.destroy()

        headers = [
            i18n.t("emp_col_id"),
            "", # Avatar placeholder
            i18n.t("emp_col_name"),
            i18n.t("emp_col_department"),
            i18n.t("emp_col_position"),
            i18n.t("emp_col_salary"),
            i18n.t("emp_col_hire_date"),
            i18n.t("emp_col_actions")
        ]

        for col_idx, text in enumerate(headers):
            lbl = ctk.CTkLabel(
                self.table_header_row,
                text=text,
                font=("Segoe UI", 12, "bold"),
                text_color="#FFFFFF"
            )
            # Center ID & Avatar, Actions; Left others; Right salary
            sticky = "w"
            if col_idx in (0, 1, 7): sticky = ""
            elif col_idx == 5: sticky = "e" # Salary right
            
            padx = 10 if sticky in ("w", "e") else 5
            lbl.grid(row=0, column=col_idx, padx=padx, sticky=sticky, pady=8)

    def draw_employee_list(self):
        # Clear scrollable list rows
        for widget in self.table_scroll_frame.winfo_children():
            widget.destroy()

        # Fetch employees using current filters
        employees = database.get_employees(filters=self.current_filters)

        if not employees:
            no_data_lbl = ctk.CTkLabel(
                self.table_scroll_frame,
                text=i18n.t("emp_no_results"),
                font=("Segoe UI", 14, "italic"),
                text_color="#A0A0B0"
            )
            no_data_lbl.grid(row=0, column=0, columnspan=8, pady=60)
            return

        for row_idx, emp in enumerate(employees):
            # Alternating row colors
            bg_color = "#2A2A3E" if row_idx % 2 == 0 else "#252538"
            
            # Row frames as parent container for mouse-over effects
            row_frame = ctk.CTkFrame(self.table_scroll_frame, height=45, fg_color=bg_color, corner_radius=4)
            row_frame.grid(row=row_idx, column=0, columnspan=8, sticky="ew", pady=2)
            row_frame.grid_propagate(False)

            for col_idx, weight in enumerate(self.col_weights):
                row_frame.grid_columnconfigure(col_idx, weight=weight, uniform="table_cols")

            # 1. ID Column
            id_lbl = ctk.CTkLabel(row_frame, text=f"#{emp['id']}", font=("Segoe UI", 12), text_color="#1E90FF")
            id_lbl.grid(row=0, column=0, sticky="", pady=8)

            # 2. Avatar Column
            avatar_lbl = ctk.CTkLabel(row_frame, text="")
            if self.default_avatar:
                avatar_lbl.configure(image=self.default_avatar)
            avatar_lbl.grid(row=0, column=1, sticky="", pady=8)

            # 3. Name Column
            name_lbl = ctk.CTkLabel(row_frame, text=f"{emp['first_name']} {emp['last_name']}", font=("Segoe UI", 12, "bold"), text_color="#FFFFFF")
            name_lbl.grid(row=0, column=2, sticky="w", padx=10, pady=8)

            # 4. Department Column
            dept_lbl = ctk.CTkLabel(row_frame, text=emp["department_name"], font=("Segoe UI", 12), text_color="#FFFFFF")
            dept_lbl.grid(row=0, column=3, sticky="w", padx=10, pady=8)

            # 5. Position Column
            pos_lbl = ctk.CTkLabel(row_frame, text=emp["position"], font=("Segoe UI", 12), text_color="#FFFFFF")
            pos_lbl.grid(row=0, column=4, sticky="w", padx=10, pady=8)

            # 6. Salary Column
            sal_str = f"{emp['salary']:,.2f} DZD"
            sal_lbl = ctk.CTkLabel(row_frame, text=sal_str, font=("Segoe UI", 12), text_color="#FFFFFF")
            sal_lbl.grid(row=0, column=5, sticky="e", padx=10, pady=8)

            # 7. Hire Date Column
            date_lbl = ctk.CTkLabel(row_frame, text=emp["hire_date"], font=("Segoe UI", 12), text_color="#FFFFFF")
            date_lbl.grid(row=0, column=6, sticky="w", padx=10, pady=8)

            # 8. Actions Column (Edit, Delete)
            actions_frame = ctk.CTkFrame(row_frame, fg_color="transparent")
            actions_frame.grid(row=0, column=7, sticky="", pady=8)

            edit_btn = ctk.CTkButton(
                actions_frame,
                text=i18n.t("emp_edit"),
                font=("Segoe UI", 11),
                fg_color="#3A3A5E",
                hover_color="#1E90FF",
                text_color="#FFFFFF",
                corner_radius=6,
                width=55,
                height=24,
                command=lambda e=emp: self.open_edit_modal(e)
            )
            edit_btn.pack(side="left", padx=3)

            delete_btn = ctk.CTkButton(
                actions_frame,
                text=i18n.t("emp_delete"),
                font=("Segoe UI", 11),
                fg_color="#FF4D4D",
                hover_color="#FF6666",
                text_color="#FFFFFF",
                corner_radius=6,
                width=55,
                height=24,
                command=lambda eid=emp["id"]: self.confirm_delete_employee(eid)
            )
            delete_btn.pack(side="left", padx=3)

    def on_filter_changed(self, event=None):
        self.current_filters["search"] = self.search_entry.get().strip()
        self.current_filters["salary_min"] = self.min_salary_entry.get().strip()
        self.current_filters["salary_max"] = self.max_salary_entry.get().strip()
        self.draw_employee_list()

    def on_dept_selected(self, selected_value):
        if selected_value == self.all_depts_text:
            self.current_filters["department_id"] = "All"
        else:
            self.current_filters["department_id"] = self.dept_map.get(selected_value, "All")
        self.draw_employee_list()

    def clear_filters(self):
        # Reset filters dict
        self.current_filters = {
            "search": "",
            "department_id": "All",
            "salary_min": "",
            "salary_max": ""
        }
        
        # Reset form fields UI
        self.search_entry.delete(0, "end")
        self.min_salary_entry.delete(0, "end")
        self.max_salary_entry.delete(0, "end")
        self.dept_var.set(self.all_depts_text)
        
        # Redraw
        self.draw_employee_list()

    def open_add_modal(self):
        EmployeeModal(self.winfo_toplevel(), employee=None, on_save_callback=self.save_new_employee)

    def save_new_employee(self, data) -> tuple[bool, str]:
        # Perform DB insertion
        success, err_key = database.add_employee(
            first_name=data["first_name"],
            last_name=data["last_name"],
            email=data["email"],
            phone=data["phone"],
            department_id=data["department_id"],
            position=data["position"],
            salary=data["salary"],
            hire_date=data["hire_date"]
        )
        if success:
            self.draw_employee_list()
            # Also refresh dashboard if it exists
            self.refresh_other_views()
        return success, err_key

    def open_edit_modal(self, employee):
        EmployeeModal(self.winfo_toplevel(), employee=employee, on_save_callback=self.save_edited_employee)

    def save_edited_employee(self, data) -> tuple[bool, str]:
        # Perform DB update
        success, err_key = database.update_employee(
            emp_id=data["id"],
            first_name=data["first_name"],
            last_name=data["last_name"],
            email=data["email"],
            phone=data["phone"],
            department_id=data["department_id"],
            position=data["position"],
            salary=data["salary"],
            hire_date=data["hire_date"]
        )
        if success:
            self.draw_employee_list()
            self.refresh_other_views()
        return success, err_key

    def confirm_delete_employee(self, emp_id):
        ConfirmDialog(
            parent=self.winfo_toplevel(),
            title=i18n.t("confirm_delete_title"),
            message=i18n.t("confirm_delete_message"),
            callback=lambda confirmed: self.delete_employee(emp_id, confirmed)
        )

    def delete_employee(self, emp_id, confirmed):
        if confirmed:
            success = database.delete_employee(emp_id)
            if success:
                self.draw_employee_list()
                self.refresh_other_views()
            else:
                # show database error popup or warning
                pass

    def export_pdf(self):
        # Fetch current filtered records
        employees = database.get_employees(filters=self.current_filters)
        
        # Trigger export dialog
        success = pdf_export.export_employee_pdf(self.winfo_toplevel(), employees)
        if not success:
            # If PDF failed, throw popup dialog
            pass

    def refresh_other_views(self):
        """Forces updating dashboard views when database records mutate"""
        shell = self.winfo_toplevel()
        if hasattr(shell, "refresh_views"):
            shell.refresh_views()
