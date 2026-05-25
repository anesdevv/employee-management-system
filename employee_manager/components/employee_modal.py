import customtkinter as ctk
from datetime import datetime
from i18n import i18n
import database

class EmployeeModal(ctk.CTkToplevel):
    def __init__(self, parent, employee=None, on_save_callback=None):
        """
        Modal window for Adding/Editing an employee.
        - parent: The parent window/frame
        - employee: dict representing an existing employee, or None if adding new
        - on_save_callback: callback function called with the form data dict
        """
        super().__init__(parent)
        self.parent = parent
        self.employee = employee
        self.on_save_callback = on_save_callback
        
        # Determine Title
        title_key = "modal_edit_title" if employee else "modal_add_title"
        self.title(i18n.t(title_key))
        
        # Geometry and Resizability (Reduced height to 580 for compatibility with all screen sizes)
        self.geometry("450x580")
        self.resizable(False, False)
        self.configure(fg_color="#1C1C2E")
        self.transient(parent)
        self.grab_set()
        
        # Center relative to parent
        self.update_idletasks()
        px = parent.winfo_x()
        py = parent.winfo_y()
        pw = parent.winfo_width()
        ph = parent.winfo_height()
        if pw <= 1 or ph <= 1:
            pw, ph = 800, 600
        x = px + (pw - 450) // 2
        y = py + (ph - 580) // 2
        self.geometry(f"+{x}+{y}")

        # Fetch departments from database
        self.depts = database.get_departments()
        self.dept_names = [d["name"] for d in self.depts]
        self.dept_map = {d["name"]: d["id"] for d in self.depts}

        # 1. Elements Title (Docked to top)
        self.header_label = ctk.CTkLabel(
            self,
            text=i18n.t(title_key),
            font=("Segoe UI", 18, "bold"),
            text_color="#1E90FF"
        )
        self.header_label.pack(side="top", pady=(15, 10))

        # 2. Bottom Buttons (Docked to bottom, guaranteeing they are ALWAYS visible)
        self.btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.btn_frame.pack(side="bottom", fill="x", padx=30, pady=(10, 20))

        self.cancel_btn = ctk.CTkButton(
            self.btn_frame,
            text=i18n.t("modal_cancel"),
            fg_color="#3A3A5E",
            hover_color="#4F4F7F",
            text_color="#FFFFFF",
            corner_radius=10,
            width=130,
            height=35,
            command=self.on_cancel
        )
        self.cancel_btn.pack(side="left", padx=10, expand=True)

        self.save_btn = ctk.CTkButton(
            self.btn_frame,
            text=i18n.t("modal_save"),
            fg_color="#1E90FF",
            hover_color="#1E70DF",
            text_color="#FFFFFF",
            corner_radius=10,
            width=130,
            height=35,
            command=self.on_save
        )
        self.save_btn.pack(side="right", padx=10, expand=True)

        # 3. Error label for validation warnings (Docked just above buttons)
        self.error_label = ctk.CTkLabel(
            self,
            text="",
            font=("Segoe UI", 12, "bold"),
            text_color="#FF4D4D",
            wraplength=380
        )
        self.error_label.pack(side="bottom", pady=(5, 5))

        # 4. Form Scrollable Frame (Occupies remaining space in the middle)
        self.form_frame = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.form_frame.pack(side="top", fill="both", expand=True, padx=30, pady=5)

        # Fields dictionary to keep tracking
        self.fields = {}

        # Layout fields
        self.create_input_field("first_name", i18n.t("modal_first_name"), required=True)
        self.create_input_field("last_name", i18n.t("modal_last_name"), required=True)
        self.create_input_field("email", i18n.t("modal_email"), required=True)
        self.create_input_field("phone", i18n.t("modal_phone"), required=False)
        self.create_dept_dropdown()
        self.create_input_field("position", i18n.t("modal_position"), required=True)
        self.create_input_field("salary", i18n.t("modal_salary"), required=True)
        
        # Hire Date field with today's date as default placeholder if adding
        default_date = datetime.today().strftime("%Y-%m-%d")
        if employee:
            default_date = employee["hire_date"]
        self.create_input_field("hire_date", i18n.t("modal_hire_date"), required=True, default_val=default_date)

        # Populating fields if editing
        if self.employee:
            self.populate_fields()

        # Handle close button
        self.protocol("WM_DELETE_WINDOW", self.on_cancel)

    def create_input_field(self, field_name, label_text, required=True, default_val=""):
        # Wrap in small frame
        frame = ctk.CTkFrame(self.form_frame, fg_color="transparent")
        frame.pack(fill="x", pady=6)
        
        # Label
        lbl_text = f"{label_text} *" if required else label_text
        lbl = ctk.CTkLabel(
            frame,
            text=lbl_text,
            font=("Segoe UI", 12),
            text_color="#A0A0B0"
        )
        lbl.pack(anchor="w", padx=5)

        # Entry input
        entry = ctk.CTkEntry(
            frame,
            fg_color="#2A2A3E",
            border_color="#3A3A5E",
            text_color="#FFFFFF",
            corner_radius=10,
            height=32,
            placeholder_text=label_text
        )
        entry.pack(fill="x", pady=2)
        if default_val:
            entry.insert(0, default_val)

        self.fields[field_name] = entry

    def create_dept_dropdown(self):
        frame = ctk.CTkFrame(self.form_frame, fg_color="transparent")
        frame.pack(fill="x", pady=6)

        lbl = ctk.CTkLabel(
            frame,
            text=f"{i18n.t('modal_department')} *",
            font=("Segoe UI", 12),
            text_color="#A0A0B0"
        )
        lbl.pack(anchor="w", padx=5)

        # Combo Option box
        self.dept_var = ctk.StringVar(value=self.dept_names[0] if self.dept_names else "")
        dropdown = ctk.CTkOptionMenu(
            frame,
            variable=self.dept_var,
            values=self.dept_names,
            fg_color="#2A2A3E",
            button_color="#1E90FF",
            button_hover_color="#1E70DF",
            dropdown_fg_color="#2A2A3E",
            dropdown_hover_color="#35354F",
            text_color="#FFFFFF",
            corner_radius=10,
            height=32
        )
        dropdown.pack(fill="x", pady=2)
        self.fields["department"] = dropdown

    def populate_fields(self):
        # Populate text fields
        self.fields["first_name"].insert(0, self.employee["first_name"])
        self.fields["last_name"].insert(0, self.employee["last_name"])
        self.fields["email"].insert(0, self.employee["email"])
        if self.employee["phone"]:
            self.fields["phone"].insert(0, self.employee["phone"])
        self.fields["position"].insert(0, self.employee["position"])
        self.fields["salary"].insert(0, str(self.employee["salary"]))
        
        # Clear default and insert employee date
        self.fields["hire_date"].delete(0, "end")
        self.fields["hire_date"].insert(0, self.employee["hire_date"])

        # Select department
        dept_id = self.employee["department_id"]
        for dept_name, did in self.dept_map.items():
            if did == dept_id:
                self.dept_var.set(dept_name)
                break

    def on_save(self):
        # Validate Inputs
        first_name = self.fields["first_name"].get().strip()
        last_name = self.fields["last_name"].get().strip()
        email = self.fields["email"].get().strip()
        phone = self.fields["phone"].get().strip()
        dept_name = self.dept_var.get()
        position = self.fields["position"].get().strip()
        salary_str = self.fields["salary"].get().strip()
        hire_date = self.fields["hire_date"].get().strip()

        # 1. Required fields checked
        if not all([first_name, last_name, email, dept_name, position, salary_str, hire_date]):
            self.show_error(i18n.t("modal_required_error"))
            return

        # 2. Validate Salary datatype
        try:
            salary = float(salary_str)
            if salary < 0:
                raise ValueError()
        except ValueError:
            self.show_error("Salary must be a positive number / Le salaire doit être un nombre positif")
            return

        # 3. Validate Hire Date ISO format YYYY-MM-DD
        try:
            datetime.strptime(hire_date, "%Y-%m-%d")
        except ValueError:
            self.show_error("Date format must be YYYY-MM-DD / Format date doit être AAAA-MM-JJ")
            return

        # Map department name to ID
        department_id = self.dept_map.get(dept_name)
        if not department_id:
            self.show_error(i18n.t("modal_required_error"))
            return

        # Formulate result dictionary
        result_data = {
            "first_name": first_name,
            "last_name": last_name,
            "email": email,
            "phone": phone,
            "department_id": department_id,
            "position": position,
            "salary": salary,
            "hire_date": hire_date
        }

        if self.employee:
            result_data["id"] = self.employee["id"]

        # Callback execution
        if self.on_save_callback:
            # Let the callback handle the DB insertion and return success status
            success, err_msg = self.on_save_callback(result_data)
            if not success:
                # If email duplicate or db error occurred, show the translated message
                translated_err = i18n.t(err_msg) if err_msg else i18n.t("error_db")
                if err_msg == "email_unique_error":
                    translated_err = "Email already exists / Cet email est déjà utilisé"
                self.show_error(translated_err)
                return

        # Close Modal on Success
        self.grab_release()
        self.destroy()

    def show_error(self, message):
        self.error_label.configure(text=message)

    def on_cancel(self):
        self.grab_release()
        self.destroy()
