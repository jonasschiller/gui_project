import customtkinter as ctk

class InfoOverlay(ctk.CTkToplevel):
    def __init__(self, parent, text, widget):
        super().__init__(parent)
        self.widget = widget # Store the widget that triggered this
        self.withdraw() # Hide initially to avoid flash
        self.overrideredirect(True)
        self.attributes("-topmost", True)
        
        # Style
        self.configure(fg_color="#1c1c1c") # Very dark, almost black
        
        # Layout
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        # Content frame with border effect
        self.frame = ctk.CTkFrame(self, fg_color="#1c1c1c", border_width=1, border_color="#555555", corner_radius=6)
        self.frame.pack(fill="both", expand=True)
        
        self.label = ctk.CTkLabel(self.frame, text=text, text_color="#eeeeee", wraplength=400, justify="left", font=("Roboto", 12))
        self.label.pack(padx=8, pady=5)
        
        
        # Dismissal handled by App global click listener now

        
        # Position logic
        self.update_idletasks()
        w = self.frame.winfo_reqwidth()
        h = self.frame.winfo_reqheight()
        
        root_x = widget.winfo_rootx()
        root_y = widget.winfo_rooty()
        
        # Position to the right of the button by default, or below if space is tight? 
        # Let's try bottom-right of button
        x = root_x + 25
        y = root_y + 10
        
        self.geometry(f"{w}x{h}+{x}+{y}")
        self.deiconify()

def add_info_btn(parent, text, app_instance):
    """
    Adds an info button to the parent widget.
    app_instance: The main App instance (or object with show_info_overlay method)
    """
    if not text: return
    btn = ctk.CTkButton(parent, text="ⓘ", width=20, height=20, 
                        fg_color="transparent", text_color="gray70", hover_color="#3B3B3B",
                        font=("Arial", 16),
                        command=lambda: app_instance.show_info_overlay(btn, text))
    btn.pack(side="left", padx=(5, 0))
    return btn
