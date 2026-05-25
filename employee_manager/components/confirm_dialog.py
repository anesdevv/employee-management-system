import customtkinter as ctk
from i18n import i18n

class ConfirmDialog(ctk.CTkToplevel):
    def __init__(self, parent, title, message, callback):
        """
        A sleek modal dialog to confirm destructive actions.
        - parent: The parent CTk window or frame
        - title: Window title
        - message: The confirmation text
        - callback: Function called with True or False depending on user choice
        """
        super().__init__(parent)
        self.parent = parent
        self.callback = callback
        
        self.title(title)
        self.geometry("400x180")
        self.resizable(False, False)
        
        # Configure look and grab focus
        self.configure(fg_color="#1C1C2E")
        self.transient(parent)
        self.grab_set()
        
        # Center relative to parent
        self.update_idletasks()
        px = parent.winfo_x()
        py = parent.winfo_y()
        pw = parent.winfo_width()
        ph = parent.winfo_height()
        
        # If parent is not fully rendered yet, fallback to default center
        if pw <= 1 or ph <= 1:
            pw = 800
            ph = 600
            
        x = px + (pw - 400) // 2
        y = py + (ph - 180) // 2
        self.geometry(f"+{x}+{y}")
        
        # UI Elements
        self.label = ctk.CTkLabel(
            self,
            text=message,
            font=("Segoe UI", 14),
            text_color="#FFFFFF",
            wraplength=360,
            justify="center"
        )
        self.label.pack(pady=(30, 20), padx=20)
        
        # Button container
        self.btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.btn_frame.pack(fill="x", padx=30, pady=(5, 10))
        
        # Cancel Button (Grey)
        self.cancel_btn = ctk.CTkButton(
            self.btn_frame,
            text=i18n.t("confirm_no"),
            fg_color="#3A3A5E",
            hover_color="#4F4F7F",
            text_color="#FFFFFF",
            corner_radius=10,
            width=130,
            height=35,
            command=self.on_cancel
        )
        self.cancel_btn.pack(side="left", padx=10, expand=True)
        
        # Destructive Confirm Button (Red)
        self.confirm_btn = ctk.CTkButton(
            self.btn_frame,
            text=i18n.t("confirm_yes"),
            fg_color="#FF4D4D",
            hover_color="#FF6666",
            text_color="#FFFFFF",
            corner_radius=10,
            width=130,
            height=35,
            command=self.on_confirm
        )
        self.confirm_btn.pack(side="right", padx=10, expand=True)
        
        # Handle manual close button click
        self.protocol("WM_DELETE_WINDOW", self.on_cancel)

    def on_confirm(self):
        self.grab_release()
        self.destroy()
        self.callback(True)

    def on_cancel(self):
        self.grab_release()
        self.destroy()
        self.callback(False)
