import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import database as db

# --- Import panel files ---
from login_panel import LoginFrame
from dashboard_panel import DashboardFrame
# --- UPDATED IMPORT ---
from inventory_panel import ProductInventoryFrame # Import from new file

# --- STYLING (Import constants defined OUTSIDE the class in dashboard_panel) ---
from dashboard_panel import (
    PRIMARY_COLOR, SECONDARY_COLOR, CONTENT_BG, SIDEBAR_FG, CARD_BG, BORDER,
    BLUE_LIGHT, BLUE_DARK, RED_LIGHT, RED_DARK,
    BAR_RED, BAR_ORANGE, BAR_YELLOW, BAR_GREEN_LIGHT, BAR_GREEN_DARK,
    FONT_BOLD_LARGE, FONT_BOLD_MEDIUM, FONT_BOLD_NORMAL, FONT_NORMAL,
    FONT_SMALL, FONT_SMALL_BOLD, FONT_ICON, FONT_PRIMARY, FONT_SECONDARY
)

BG_COLOR = CONTENT_BG

class App(tk.Tk):
    # (App class code remains the same as the previous version)
    def __init__(self):
        super().__init__()
        self.title("HandyPro Inventory Management")
        self.geometry("1400x900")
        try:
            logo_img = Image.open("assets/handypro_logo.png")
            logo_img = logo_img.resize((120, 48), Image.LANCZOS)
            self.logo_photo = ImageTk.PhotoImage(logo_img)
        except Exception as e:
            print(f"Error loading header logo: {e}")
            self.logo_photo = None
        self.container = tk.Frame(self)
        self.container.pack(fill="both", expand=True)
        # --- Configure Global Styles ---
        style = ttk.Style(self)
        style.theme_use('clam')
        style.configure(
            'TButton', background=PRIMARY_COLOR, foreground='white',
            font=FONT_NORMAL, padding=5, relief='flat', borderwidth=0
        )
        style.map('TButton', background=[('active', SECONDARY_COLOR)])
        style.configure('TCombobox',
                        fieldbackground=CARD_BG, background=CARD_BG, foreground=FONT_PRIMARY,
                        arrowcolor=PRIMARY_COLOR, selectbackground=SECONDARY_COLOR,
                        selectforeground='white', font=FONT_SMALL)
        style.configure('Treeview.Heading', font=FONT_BOLD_NORMAL, background=CONTENT_BG, relief='flat')
        style.map('Treeview.Heading', background=[('active', BORDER)])
        style.configure('Treeview', rowheight=30, font=FONT_NORMAL, background=CARD_BG, fieldbackground=CARD_BG, foreground=FONT_PRIMARY)
        style.map("Treeview", background=[('selected', SECONDARY_COLOR)], foreground=[('selected', 'white')])
        style.layout("Treeview", [('Treeview.treearea', {'sticky': 'nswe'})])
        self.show_login_frame()

    def show_login_frame(self):
        self.clear_frames()
        login_frame = LoginFrame(self.container, self)
        login_frame.pack(fill="both", expand=True)

    def show_main_application(self):
        self.clear_frames()
        main_app_frame = MainApplicationFrame(self.container, self)
        main_app_frame.pack(fill="both", expand=True)

    def clear_frames(self):
        for widget in self.container.winfo_children():
            widget.destroy()

class MainApplicationFrame(tk.Frame):
    # (MainApplicationFrame class code remains the same as the previous version)
    def __init__(self, parent, controller: App):
        super().__init__(parent, bg=BG_COLOR)
        self.controller = controller
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.create_sidebar()
        self.create_header()
        self.content_area = tk.Frame(self, bg=BG_COLOR)
        self.content_area.grid(row=1, column=1, sticky="nsew")
        self.show_dashboard()

    def create_sidebar(self):
        sidebar = tk.Frame(self, bg=PRIMARY_COLOR, width=220)
        sidebar.grid(row=0, column=0, rowspan=2, sticky="nsw")
        sidebar.grid_rowconfigure(3, weight=1)
        profile_frame = tk.Frame(sidebar, bg=PRIMARY_COLOR)
        profile_frame.pack(pady=30, padx=20)
        tk.Label(profile_frame, text="👤", font=("Arial", 60), bg=PRIMARY_COLOR, fg=SIDEBAR_FG).pack()
        tk.Label(profile_frame, text="Admin", font=FONT_BOLD_MEDIUM, bg=PRIMARY_COLOR, fg=SIDEBAR_FG).pack()
        btn_kwargs = {
            "font": FONT_BOLD_NORMAL, "bg": PRIMARY_COLOR, "fg": SIDEBAR_FG,
            "relief": "flat", "anchor": "w", "padx": 20, "pady": 12,
             "activebackground": SECONDARY_COLOR, "activeforeground": SIDEBAR_FG,
             "borderwidth": 0
        }
        self.dashboard_btn = tk.Button(sidebar, text="📊 Dashboard", **btn_kwargs, command=self.show_dashboard)
        self.dashboard_btn.pack(fill="x", pady=(10,5), padx=10)
        self.inventory_btn = tk.Button(sidebar, text="📦 Inventory", **btn_kwargs, command=self.show_inventory)
        self.inventory_btn.pack(fill="x", pady=5, padx=10)
        self.dashboard_btn.config(bg=SECONDARY_COLOR)
        logout_btn = tk.Button(sidebar, text="🚪 Logout", **btn_kwargs, command=self.controller.show_login_frame)
        logout_btn.pack(side="bottom", fill="x", pady=20, padx=10)

    def create_header(self):
        header_frame = tk.Frame(self, bg=CARD_BG, height=70, highlightthickness=1, highlightbackground=BORDER)
        header_frame.grid(row=0, column=1, sticky="nsew")
        header_frame.pack_propagate(False)
        if self.controller.logo_photo:
            logo_label = tk.Label(header_frame, image=self.controller.logo_photo, bg=CARD_BG)
            logo_label.pack(side="left", padx=25)
        else:
            tk.Label(header_frame, text="HANDYPRO", font=("Arial", 20, "bold"), bg=CARD_BG, fg=FONT_PRIMARY).pack(side="left", padx=25)
        search_outer_frame = tk.Frame(header_frame, bg=CARD_BG)
        search_outer_frame.pack(side="right", padx=25, pady=10)
        search_frame = tk.Frame(search_outer_frame, bg=CARD_BG, highlightthickness=1, highlightbackground=BORDER)
        search_frame.pack()
        search_icon = tk.Label(search_frame, text="🔍", bg=CARD_BG, font=FONT_NORMAL)
        search_icon.pack(side=tk.RIGHT, padx=(5, 10))
        search_entry = tk.Entry(search_frame, font=FONT_NORMAL, relief=tk.FLAT, width=35, bg=CARD_BG, fg=FONT_SECONDARY)
        search_entry.insert(0, "Search products")
        search_entry.bind("<FocusIn>", lambda e: e.widget.delete(0, tk.END) if e.widget.get() == "Search products" else None)
        search_entry.bind("<FocusOut>", lambda e: e.widget.insert(0, "Search products") if not e.widget.get() else None)
        search_entry.pack(side=tk.LEFT, pady=8, padx=(10, 0))

    def clear_content_area(self):
        for widget in self.content_area.winfo_children():
            widget.destroy()

    def show_dashboard(self):
        self.clear_content_area()
        self.dashboard_btn.config(bg=SECONDARY_COLOR)
        self.inventory_btn.config(bg=PRIMARY_COLOR)
        dashboard_frame = DashboardFrame(self.content_area, self.controller)
        dashboard_frame.pack(fill="both", expand=True)

    def show_inventory(self):
        self.clear_content_area()
        self.dashboard_btn.config(bg=PRIMARY_COLOR)
        self.inventory_btn.config(bg=SECONDARY_COLOR)
        # Use the imported frame
        inventory_frame = ProductInventoryFrame(self.content_area, self.controller)
        inventory_frame.pack(fill="both", expand=True)

# --- Run the Application ---
if __name__ == "__main__":
    app = App()
    app.mainloop()