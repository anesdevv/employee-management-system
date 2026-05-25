import customtkinter as ctk
from i18n import i18n
import database
from components.confirm_dialog import ConfirmDialog

class DepartmentModal(ctk.CTkToplevel):
    def __init__(self, parent, on_save_callback):
        super().__init__(parent)
        self.on_save_callback = on_save_callback
        
        self.title(i18n.t("dept_add"))
        self.geometry("380x220")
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
        x = px + (pw - 380) // 2
        y = py + (ph - 220) // 2
        self.geometry(f"+{x}+{y}")

        # Label
        self.lbl = ctk.CTkLabel(
            self,
            text=f"{i18n.t('dept_col_name')} *",
            font=("Segoe UI", 13, "bold"),
            text_color="#FFFFFF"
        )
        self.lbl.pack(anchor="w", padx=30, pady=(25, 5))

        # Entry
        self.name_entry = ctk.CTkEntry(
            self,
            fg_color="#2A2A3E",
            border_color="#3A3A5E",
            text_color="#FFFFFF",
            corner_radius=10,
            height=36,
            placeholder_text=i18n.t("dept_col_name")
        )
        self.name_entry.pack(fill="x", padx=30, pady=5)
        self.name_entry.focus_set()

        # Error label
        self.error_label = ctk.CTkLabel(
            self,
            text="",
            font=("Segoe UI", 11, "bold"),
            text_color="#FF4D4D"
        )
        self.error_label.pack(pady=5)

        # Buttons
        self.btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.btn_frame.pack(fill="x", padx=30, pady=(5, 20))

        self.cancel_btn = ctk.CTkButton(
            self.btn_frame,
            text=i18n.t("modal_cancel"),
            fg_color="#3A3A5E",
            hover_color="#4F4F7F",
            text_color="#FFFFFF",
            corner_radius=10,
            width=110,
            height=35,
            command=self.destroy
        )
        self.cancel_btn.pack(side="left", padx=5, expand=True)

        self.save_btn = ctk.CTkButton(
            self.btn_frame,
            text=i18n.t("modal_save"),
            fg_color="#1E90FF",
            hover_color="#1E70DF",
            text_color="#FFFFFF",
            corner_radius=10,
            width=110,
            height=35,
            command=self.on_save
        )
        self.save_btn.pack(side="right", padx=5, expand=True)

        # Bind Enter
        self.name_entry.bind("<Return>", lambda e: self.on_save())

    def on_save(self):
        name = self.name_entry.get().strip()
        if not name:
            self.error_label.configure(text=i18n.t("modal_required_error"))
            return

        success = self.on_save_callback(name)
        if success:
            self.grab_release()
            self.destroy()
        else:
            self.error_label.configure(text="Name already exists / Ce nom existe déjà")


class DepartmentsView(ctk.CTkFrame):
    def __init__(self, parent, **kwargs):
        super().__init__(parent, fg_color="#1C1C2E", **kwargs)

        # Main layout configuration
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=0)  # Header bar
        self.grid_rowconfigure(1, weight=1)  # Table container

        # 1. Header Toolbar
        self.header_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.header_frame.grid(row=0, column=0, padx=30, pady=(25, 15), sticky="ew")

        self.title_lbl = ctk.CTkLabel(
            self.header_frame,
            text=i18n.t("nav_departments"),
            font=("Segoe UI", 24, "bold"),
            text_color="#FFFFFF"
        )
        self.title_lbl.pack(side="left")

        self.add_btn = ctk.CTkButton(
            self.header_frame,
            text=f"🏢  {i18n.t('dept_add')}",
            fg_color="#1E90FF",
            hover_color="#1E70DF",
            text_color="#FFFFFF",
            corner_radius=10,
            height=35,
            font=("Segoe UI", 12, "bold"),
            command=self.open_add_modal
        )
        self.add_btn.pack(side="right")

        # 2. Table Container Frame
        self.table_container = ctk.CTkFrame(
            self,
            fg_color="#2A2A3E",
            border_color="#3A3A5E",
            border_width=1,
            corner_radius=10
        )
        self.table_container.grid(row=1, column=0, padx=30, pady=(5, 30), sticky="nsew")
        self.table_container.grid_columnconfigure(0, weight=1)
        self.table_container.grid_rowconfigure(1, weight=1)

        # Fixed table headers
        self.table_header_row = ctk.CTkFrame(self.table_container, height=40, fg_color="#35354F", corner_radius=0)
        self.table_header_row.grid(row=0, column=0, sticky="ew", padx=(1, 17), pady=1)
        self.table_header_row.grid_propagate(False)

        # Scrollable Department list
        self.table_scroll_frame = ctk.CTkScrollableFrame(
            self.table_container,
            fg_color="transparent",
            corner_radius=0
        )
        self.table_scroll_frame.grid(row=1, column=0, sticky="nsew", padx=1, pady=(0, 1))

        # Col Weights: ID(1), Name(3), Headcount(2), Actions(2)
        self.col_weights = [1, 3, 2, 2]
        
        for col_idx, weight in enumerate(self.col_weights):
            self.table_header_row.grid_columnconfigure(col_idx, weight=weight, uniform="dept_cols")
            self.table_scroll_frame.grid_columnconfigure(col_idx, weight=weight, uniform="dept_cols")

        # Alert label for deletion errors
        self.alert_frame = ctk.CTkFrame(self, height=35, fg_color="transparent")
        self.alert_lbl = ctk.CTkLabel(
            self.alert_frame,
            text="",
            font=("Segoe UI", 12, "bold"),
            text_color="#FF4D4D"
        )
        self.alert_lbl.pack(pady=2)

        # Load initial data
        self.refresh()

    def refresh(self):
        # Update text layouts
        self.title_lbl.configure(text=i18n.t("nav_departments"))
        self.add_btn.configure(text=f"🏢  {i18n.t('dept_add')}")
        self.alert_lbl.configure(text="") # Clear alert

        self.draw_table_headers()
        self.draw_departments_list()

    def draw_table_headers(self):
        for widget in self.table_header_row.winfo_children():
            widget.destroy()

        headers = [
            i18n.t("dept_col_id"),
            i18n.t("dept_col_name"),
            i18n.t("dept_col_count"),
            i18n.t("dept_col_actions")
        ]

        for col_idx, text in enumerate(headers):
            lbl = ctk.CTkLabel(
                self.table_header_row,
                text=text,
                font=("Segoe UI", 12, "bold"),
                text_color="#FFFFFF"
            )
            # Alignment logic
            sticky = "w"
            if col_idx in (0, 3): sticky = ""
            elif col_idx == 2: sticky = ""
            
            padx = 15 if sticky == "w" else 5
            lbl.grid(row=0, column=col_idx, padx=padx, sticky=sticky, pady=8)

    def draw_departments_list(self):
        for widget in self.table_scroll_frame.winfo_children():
            widget.destroy()

        departments = database.get_departments()

        if not departments:
            no_data_lbl = ctk.CTkLabel(
                self.table_scroll_frame,
                text=i18n.t("dept_no_results"),
                font=("Segoe UI", 14, "italic"),
                text_color="#A0A0B0"
            )
            no_data_lbl.grid(row=0, column=0, columnspan=4, pady=60)
            return

        for row_idx, dept in enumerate(departments):
            bg_color = "#2A2A3E" if row_idx % 2 == 0 else "#252538"
            
            row_frame = ctk.CTkFrame(self.table_scroll_frame, height=45, fg_color=bg_color, corner_radius=4)
            row_frame.grid(row=row_idx, column=0, columnspan=4, sticky="ew", pady=2)
            row_frame.grid_propagate(False)

            for col_idx, weight in enumerate(self.col_weights):
                row_frame.grid_columnconfigure(col_idx, weight=weight, uniform="dept_cols")

            # 1. ID Column
            id_lbl = ctk.CTkLabel(row_frame, text=f"#{dept['id']}", font=("Segoe UI", 12), text_color="#1E90FF")
            id_lbl.grid(row=0, column=0, sticky="", pady=8)

            # 2. Name Column
            name_lbl = ctk.CTkLabel(row_frame, text=dept["name"], font=("Segoe UI", 12, "bold"), text_color="#FFFFFF")
            name_lbl.grid(row=0, column=1, sticky="w", padx=15, pady=8)

            # 3. Employee Count Column
            count_lbl = ctk.CTkLabel(row_frame, text=str(dept["employee_count"]), font=("Segoe UI", 12), text_color="#FFFFFF")
            count_lbl.grid(row=0, column=2, sticky="", pady=8)

            # 4. Actions Column (Delete button)
            actions_frame = ctk.CTkFrame(row_frame, fg_color="transparent")
            actions_frame.grid(row=0, column=3, sticky="", pady=8)

            delete_btn = ctk.CTkButton(
                actions_frame,
                text=i18n.t("emp_delete"),
                font=("Segoe UI", 11),
                fg_color="#FF4D4D",
                hover_color="#FF6666",
                text_color="#FFFFFF",
                corner_radius=6,
                width=70,
                height=24,
                command=lambda did=dept["id"]: self.confirm_delete_department(did)
            )
            delete_btn.pack(side="left", padx=3)

    def open_add_modal(self):
        DepartmentModal(self.winfo_toplevel(), on_save_callback=self.save_new_department)

    def save_new_department(self, name) -> bool:
        success = database.add_department(name)
        if success:
            self.refresh()
            self.refresh_other_views()
        return success

    def confirm_delete_department(self, dept_id):
        # We manually verify active employees count first
        # to trigger a cleaner error popup instead of dialog confirm if we fail right away
        for dept in database.get_departments():
            if dept["id"] == dept_id and dept["employee_count"] > 0:
                self.show_alert(i18n.t("dept_delete_error"))
                return

        # Clear alert and proceed to confirmation
        self.alert_lbl.configure(text="")
        ConfirmDialog(
            parent=self.winfo_toplevel(),
            title=i18n.t("confirm_delete_title"),
            message="Are you sure you want to delete this department? / Voulez-vous vraiment supprimer ce département ?",
            callback=lambda confirmed: self.delete_department(dept_id, confirmed)
        )

    def delete_department(self, dept_id, confirmed):
        if confirmed:
            success, err_key = database.delete_department(dept_id)
            if success:
                self.refresh()
                self.refresh_other_views()
            else:
                self.show_alert(i18n.t(err_key))

    def show_alert(self, text):
        self.alert_lbl.configure(text=text)
        self.alert_frame.grid(row=2, column=0, pady=(0, 10))
        # Clear alert after 4 seconds
        self.after(4000, lambda: self.alert_lbl.configure(text=""))

    def refresh_other_views(self):
        shell = self.winfo_toplevel()
        if hasattr(shell, "refresh_views"):
            shell.refresh_views()
