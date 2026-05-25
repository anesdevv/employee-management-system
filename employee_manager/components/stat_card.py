import customtkinter as ctk

class StatCard(ctk.CTkFrame):
    def __init__(self, parent, icon, title, value, **kwargs):
        super().__init__(
            parent, 
            corner_radius=10, 
            fg_color="#2A2A3E", 
            border_color="#3A3A5E", 
            border_width=1,
            **kwargs
        )
        
        # Configure layout grid
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure((0, 1, 2), weight=0)

        # Base colors for hover transition
        self.default_bg = "#2A2A3E"
        self.hover_bg = "#35354F"

        # Content Elements
        # Top-Left Icon/Symbol (supports both text/emoji or CTkImage)
        if isinstance(icon, str):
            self.icon_label = ctk.CTkLabel(
                self,
                text=icon,
                font=("Segoe UI", 24),
                text_color="#1E90FF"
            )
        else:
            self.icon_label = ctk.CTkLabel(
                self,
                image=icon,
                text=""
            )
        self.icon_label.grid(row=0, column=0, padx=15, pady=(15, 5), sticky="w")

        # Central Value
        self.value_label = ctk.CTkLabel(
            self,
            text=str(value),
            font=("Segoe UI", 22, "bold"),
            text_color="#FFFFFF"
        )
        self.value_label.grid(row=1, column=0, padx=15, pady=2, sticky="w")

        # Bottom Title/Label
        self.title_label = ctk.CTkLabel(
            self,
            text=title,
            font=("Segoe UI", 12),
            text_color="#A0A0B0"
        )
        self.title_label.grid(row=2, column=0, padx=15, pady=(2, 15), sticky="w")

        # Bind hover events recursively to self and children for robust effect
        for widget in (self, self.icon_label, self.value_label, self.title_label):
            widget.bind("<Enter>", self.on_enter)
            widget.bind("<Leave>", self.on_leave)

    def on_enter(self, event=None):
        self.configure(fg_color=self.hover_bg)

    def on_leave(self, event=None):
        self.configure(fg_color=self.default_bg)

    def update_values(self, title, value):
        self.title_label.configure(text=title)
        self.value_label.configure(text=str(value))
