import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import database as db

FONT_NAME = "Arial" # Local constant is fine here

class LoginFrame(tk.Frame):
    """The Login Screen."""
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.configure(bg="#E0EBEB")

        main_frame = tk.Frame(self, bg="white", bd=2, relief="solid", borderwidth=1)
        main_frame.place(relx=0.5, rely=0.5, anchor="center")

        left_frame = tk.Frame(main_frame, bg="#E0EBEB", width=400, height=400)
        left_frame.pack(side="left", fill="both", expand=True, padx=20, pady=20)
        logo_path = "assets/handypro_logo.png"
        try:
            img = Image.open(logo_path)
            img = img.resize((250, 100), Image.LANCZOS)
            self.logo_image = ImageTk.PhotoImage(img)
            logo_label = tk.Label(left_frame, image=self.logo_image, bg="#E0EBEB")
            logo_label.place(relx=0.5, rely=0.5, anchor="center")
        except FileNotFoundError:
            error_message = f"HANDYPRO\n\n(Logo not found at\n{logo_path})"
            logo_label = tk.Label(left_frame, text=error_message, font=(FONT_NAME, 18, "bold"), bg="#E0EBEB", fg="#333")
            logo_label.place(relx=0.5, rely=0.5, anchor="center")
        except Exception as e:
            print(f"Error loading login logo: {e}")

        right_frame = tk.Frame(main_frame, bg="white", width=400, height=400)
        right_frame.pack(side="right", fill="both", expand=True, padx=40, pady=40)

        title_label = tk.Label(right_frame, text="Login", font=("Arial", 24, "bold"), bg="white")
        title_label.pack(pady=(20, 30))

        email_label = tk.Label(right_frame, text="Email address", font=(FONT_NAME, 12), bg="white")
        email_label.pack(anchor="w")
        self.email_entry = ttk.Entry(right_frame, font=(FONT_NAME, 12), width=40)
        self.email_entry.pack(pady=5, ipady=5)

        password_label = tk.Label(right_frame, text="Password", font=(FONT_NAME, 12), bg="white")
        password_label.pack(anchor="w", pady=(10, 0))
        self.password_entry = ttk.Entry(right_frame, show="*", font=(FONT_NAME, 12), width=40)
        self.password_entry.pack(pady=5, ipady=5)

        self.password_entry.bind("<Return>", self.handle_login)

        # Assuming TButton style is defined in main.py's App class
        login_button = ttk.Button(right_frame, text="Log in", command=self.handle_login, style="TButton")
        login_button.pack(pady=30, fill="x")

    def handle_login(self, event=None):
        """Gets credentials and validates them."""
        email = self.email_entry.get()
        password = self.password_entry.get()
        if not email or not password:
            messagebox.showerror("Login Failed", "Email and Password are required.")
            return

        if db.check_login(email, password):
            self.controller.show_main_application() # Switch to main app frame
        else:
            messagebox.showerror("Login Failed", "Invalid credentials. Please try again.")