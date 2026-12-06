import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from PIL import Image, ImageTk
import os # For path manipulation
import shutil # For copying files
import database as db

# Import constants for styling (ensure dashboard_panel.py has them outside class)
try:
    from dashboard_panel import (
        CONTENT_BG, CARD_BG, BORDER, PRIMARY_COLOR, SECONDARY_COLOR,
        FONT_BOLD_NORMAL, FONT_NORMAL, FONT_SMALL, FONT_SMALL_BOLD,
        FONT_PRIMARY, FONT_SECONDARY
    )
except ImportError:
    print("Warning: Could not import styles from dashboard_panel. Using fallback.")
    # Fallback basic styles if import fails
    CONTENT_BG = "#F0F0F0"; CARD_BG = "white"; BORDER = "#CCCCCC"; PRIMARY_COLOR="#00796B"; SECONDARY_COLOR="#004D40"
    FONT_BOLD_NORMAL = ("Arial", 12, "bold"); FONT_NORMAL = ("Arial", 12); FONT_SMALL = ("Arial", 10)
    FONT_SMALL_BOLD = ("Arial", 10, "bold"); FONT_PRIMARY = "black"; FONT_SECONDARY="grey"


class AddProductModal(tk.Toplevel):
    """Modal window for adding a new product."""

    def __init__(self, parent_frame):
        super().__init__(parent_frame) # parent_frame is the inventory_panel frame
        self.parent_frame = parent_frame # To call refresh later

        self.title("Add New Product")
        self.geometry("800x500") # Adjust size as needed
        self.configure(bg=CONTENT_BG)
        self.resizable(False, False)

        # --- Data ---
        self.image_path_source = None # Full path of the chosen image (local file)
        # self.image_path_destination not needed until copy for Add modal
        self.categories_dict = db.get_categories_dict()
        self.brands_dict = db.get_brands_dict()

        # --- Layout ---
        main_frame = tk.Frame(self, bg=CARD_BG, bd=1, relief="solid", highlightbackground=BORDER, highlightthickness=1)
        main_frame.pack(padx=20, pady=20, fill="both", expand=True)

        # Split into Left (Image) and Right (Form)
        left_frame = tk.Frame(main_frame, bg=CARD_BG, width=300)
        left_frame.pack(side="left", fill="y", padx=(20, 10), pady=20)
        left_frame.pack_propagate(False) # Prevent shrinking

        right_frame = tk.Frame(main_frame, bg=CARD_BG)
        right_frame.pack(side="right", fill="both", expand=True, padx=(10, 20), pady=20)

        # --- Left Frame Content ---
        # Initial placeholder for image
        self.image_label = tk.Label(left_frame, text="🖼️", font=("Arial", 100), bg="#E0E0E0", fg=FONT_SECONDARY, width=15, height=7)
        self.image_label.pack(pady=(10, 10))
        # Ensure label can show large icon
        self.image_label.config(width=250, height=250, compound="center") # Set fixed size for consistency

        choose_file_btn = ttk.Button(left_frame, text="Choose File", command=self.choose_image, style='TButton')
        choose_file_btn.pack(pady=10)

        # --- Right Frame Content (Form) ---
        form_grid_options = {'padx': 5, 'pady': 6, 'sticky': 'w'}
        entry_width = 35

        # Product Name
        tk.Label(right_frame, text="Product Name:", font=FONT_SMALL, bg=CARD_BG).grid(row=0, column=0, **form_grid_options)
        self.name_entry = ttk.Entry(right_frame, font=FONT_NORMAL, width=entry_width + 18) # Wider
        self.name_entry.grid(row=1, column=0, columnspan=4, pady=(0, 10), ipady=4, sticky='ew')

        # Brand
        tk.Label(right_frame, text="Brand:", font=FONT_SMALL, bg=CARD_BG).grid(row=2, column=0, **form_grid_options)
        self.brand_combo = ttk.Combobox(right_frame, values=list(self.brands_dict.keys()), state="readonly", width=entry_width-2, style='TCombobox')
        self.brand_combo.grid(row=3, column=0, columnspan=2, pady=(0, 10), ipady=4, sticky='ew')

        # Code
        tk.Label(right_frame, text="Code:", font=FONT_SMALL, bg=CARD_BG).grid(row=2, column=2, **form_grid_options)
        self.code_entry = ttk.Entry(right_frame, font=FONT_NORMAL, width=entry_width-18)
        self.code_entry.grid(row=3, column=2, columnspan=2, pady=(0, 10), ipady=4, sticky='ew')

        # Category
        tk.Label(right_frame, text="Category:", font=FONT_SMALL, bg=CARD_BG).grid(row=4, column=0, **form_grid_options)
        self.category_combo = ttk.Combobox(right_frame, values=list(self.categories_dict.keys()), state="readonly", width=entry_width-2, style='TCombobox')
        self.category_combo.grid(row=5, column=0, columnspan=2, pady=(0, 10), ipady=4, sticky='ew')

        # Purchase Price
        tk.Label(right_frame, text="Purchase Price:", font=FONT_SMALL, bg=CARD_BG).grid(row=6, column=0, **form_grid_options)
        self.purchase_price_entry = ttk.Entry(right_frame, font=FONT_NORMAL, width=entry_width-2)
        self.purchase_price_entry.grid(row=7, column=0, columnspan=2, pady=(0, 10), ipady=4, sticky='ew')

        # Selling Price
        tk.Label(right_frame, text="Selling Price:", font=FONT_SMALL, bg=CARD_BG).grid(row=6, column=2, **form_grid_options)
        self.selling_price_entry = ttk.Entry(right_frame, font=FONT_NORMAL, width=entry_width-18)
        self.selling_price_entry.grid(row=7, column=2, columnspan=2, pady=(0, 10), ipady=4, sticky='ew')

        # Stocks
        tk.Label(right_frame, text="Stocks:", font=FONT_SMALL, bg=CARD_BG).grid(row=8, column=0, **form_grid_options)
        self.stocks_entry = ttk.Entry(right_frame, font=FONT_NORMAL, width=entry_width-2)
        self.stocks_entry.grid(row=9, column=0, columnspan=2, pady=(0, 20), ipady=4, sticky='ew') # More padding below

        # Make columns expand
        right_frame.grid_columnconfigure((0,1,2,3), weight=1)

        # --- Bottom Buttons ---
        button_frame = tk.Frame(main_frame, bg=CARD_BG)
        button_frame.pack(side="bottom", fill="x", padx=20, pady=(0, 20))

        exit_btn = ttk.Button(button_frame, text="Exit", command=self.destroy, style='TButton')
        exit_btn.pack(side="right", padx=(10, 0))

        add_btn = ttk.Button(button_frame, text="Add Product", command=self.add_product, style='TButton')
        add_btn.pack(side="right")

    def choose_image(self):
        """Opens file dialog to choose an image and displays preview."""
        file_path = filedialog.askopenfilename(
            title="Select Product Image",
            filetypes=[("Image Files", "*.png *.jpg *.jpeg *.gif *.bmp")]
        )
        if not file_path:
            return # User cancelled

        self.image_path_source = file_path
        print(f"Image selected: {self.image_path_source}")

        try:
            img = Image.open(file_path)
            # Resize for preview (adjust size as needed)
            img.thumbnail((250, 250)) # Use thumbnail to maintain aspect ratio
            self.preview_image = ImageTk.PhotoImage(img) # Store reference

            # Update label to show image instead of icon
            self.image_label.config(image=self.preview_image, text="", compound="image") # Set compound to 'image'
        except Exception as e:
            messagebox.showerror("Image Error", f"Could not load image:\n{e}")
            self.image_path_source = None
            # Reset to placeholder if error
            self.image_label.config(image="", text="🖼️", font=("Arial", 100), compound="center") # Reset text, compound

    def copy_image_to_assets(self):
        """Copies the chosen image to the assets/products folder."""
        if not self.image_path_source:
            return None # No image chosen

        # Create target directory if it doesn't exist
        target_dir = os.path.join("assets", "products") # Subfolder for product images
        os.makedirs(target_dir, exist_ok=True)

        # Create a unique-ish filename (e.g., based on product code or timestamp)
        base_filename = os.path.basename(self.image_path_source)
        filename, file_extension = os.path.splitext(base_filename)
        product_code = self.code_entry.get().strip()
        # Use product code if available, otherwise a generic name
        if product_code:
            safe_filename = f"{product_code}{file_extension}" # e.g., HP-1001.jpg
        else:
            safe_filename = f"product_{os.urandom(4).hex()}{file_extension}" # Fallback to random hex

        destination_path_full = os.path.join(target_dir, safe_filename)
        relative_path_for_db = os.path.join("products", safe_filename).replace("\\", "/") # Use forward slashes for DB

        try:
            shutil.copy2(self.image_path_source, destination_path_full) # copy2 preserves metadata
            print(f"Image copied to: {destination_path_full}")
            return relative_path_for_db # Return the relative path
        except Exception as e:
            messagebox.showerror("File Copy Error", f"Could not copy image file:\n{e}")
            return None


    def add_product(self):
        """Gathers data, validates, copies image, and inserts into DB."""
        # 1. Gather Data
        name = self.name_entry.get().strip()
        code = self.code_entry.get().strip()
        category_name = self.category_combo.get()
        brand_name = self.brand_combo.get()
        purchase_price_str = self.purchase_price_entry.get().strip()
        selling_price_str = self.selling_price_entry.get().strip()
        stocks_str = self.stocks_entry.get().strip()

        # 2. Validate Data
        if not all([name, code, category_name, brand_name, purchase_price_str, selling_price_str, stocks_str]):
            messagebox.showerror("Validation Error", "All fields except image are required.")
            return

        try:
            purchase_price = float(purchase_price_str)
            selling_price = float(selling_price_str)
            stocks = int(stocks_str)
            if purchase_price < 0 or selling_price < 0 or stocks < 0:
                raise ValueError("Prices and stocks cannot be negative.")
        except ValueError as e:
            messagebox.showerror("Validation Error", f"Invalid number format for price or stocks:\n{e}")
            return

        # Get IDs from dictionaries
        category_id = self.categories_dict.get(category_name)
        brand_id = self.brands_dict.get(brand_name)

        if category_id is None or brand_id is None:
             messagebox.showerror("Validation Error", "Selected Brand or Category is invalid.")
             return

        # 3. Handle Image (Copy and get relative path)
        relative_image_path = None
        if self.image_path_source: # Only try to copy if an image was chosen
            relative_image_path = self.copy_image_to_assets()
            if relative_image_path is None:
                 messagebox.showerror("Image Error", "Failed to process the chosen image.")
                 return

        # 4. Insert into Database
        success, message = db.insert_product(
            name, code, category_id, brand_id,
            purchase_price, selling_price, stocks,
            relative_image_path # Pass the relative path
        )

        # 5. Show Feedback and Refresh Parent
        if success:
            messagebox.showinfo("Success", message)
            self.parent_frame.load_products() # Refresh the inventory list
            self.destroy() # Close the modal
        else:
            messagebox.showerror("Database Error", message)


class EditProductModal(tk.Toplevel):
    """Modal window for editing an existing product."""

    def __init__(self, parent_frame, product_id):
        super().__init__(parent_frame)
        self.parent_frame = parent_frame
        self.product_id = product_id

        # --- Fetch Product Data ---
        self.product_data = db.get_product_details(self.product_id)
        if not self.product_data:
            messagebox.showerror("Error", f"Could not load product data for ID: {self.product_id}")
            self.destroy()
            return

        self.title(f"Edit Product - {self.product_data.get('name', '')}")
        self.geometry("800x550") # Slightly taller for stock fields
        self.configure(bg=CONTENT_BG)
        self.resizable(False, False)

        # --- Data ---
        self.image_path_source = None # Full path if new image chosen (local file)
        # Store current image path from DB; this is what will be passed to update_product if no new image chosen
        self.image_path_for_db = self.product_data.get('image_url')
        self.categories_dict = db.get_categories_dict()
        self.brands_dict = db.get_brands_dict()

        # --- Layout ---
        main_frame = tk.Frame(self, bg=CARD_BG, bd=1, relief="solid", highlightbackground=BORDER, highlightthickness=1)
        main_frame.pack(padx=20, pady=20, fill="both", expand=True)

        left_frame = tk.Frame(main_frame, bg=CARD_BG, width=300)
        left_frame.pack(side="left", fill="y", padx=(20, 10), pady=20)
        left_frame.pack_propagate(False)

        right_frame = tk.Frame(main_frame, bg=CARD_BG)
        right_frame.pack(side="right", fill="both", expand=True, padx=(10, 20), pady=20)

        # --- Left Frame Content (Image) ---
        self.image_label = tk.Label(left_frame, text="🖼️", font=("Arial", 100), bg="#E0E0E0", fg=FONT_SECONDARY, width=15, height=7)
        self.image_label.pack(pady=(10, 10))
        # Ensure label can show large icon or image
        self.image_label.config(width=250, height=250, compound="center")
        self.load_and_display_current_image() # Load existing image

        choose_file_btn = ttk.Button(left_frame, text="Choose New File", command=self.choose_image, style='TButton')
        choose_file_btn.pack(pady=10)

        # --- Right Frame Content (Form) ---
        form_grid_options = {'padx': 5, 'pady': 6, 'sticky': 'w'}
        entry_width = 35

        # Product Name
        tk.Label(right_frame, text="Product Name:", font=FONT_SMALL, bg=CARD_BG).grid(row=0, column=0, **form_grid_options)
        self.name_entry = ttk.Entry(right_frame, font=FONT_NORMAL, width=entry_width + 18)
        self.name_entry.grid(row=1, column=0, columnspan=4, pady=(0, 10), ipady=4, sticky='ew')
        self.name_entry.insert(0, self.product_data.get('name', '')) # Populate

        # Brand
        tk.Label(right_frame, text="Brand:", font=FONT_SMALL, bg=CARD_BG).grid(row=2, column=0, **form_grid_options)
        brand_names = sorted(list(self.brands_dict.keys())) # Sort for combobox
        self.brand_combo = ttk.Combobox(right_frame, values=brand_names, state="readonly", width=entry_width-2, style='TCombobox')
        self.brand_combo.grid(row=3, column=0, columnspan=2, pady=(0, 10), ipady=4, sticky='ew')
        try: # Set current brand
            current_brand = self.product_data.get('brand_name', '')
            if current_brand in brand_names:
                self.brand_combo.set(current_brand)
        except Exception as e: print(f"Error setting brand combo: {e}"); pass

        # Code
        tk.Label(right_frame, text="Code:", font=FONT_SMALL, bg=CARD_BG).grid(row=2, column=2, **form_grid_options)
        self.code_entry = ttk.Entry(right_frame, font=FONT_NORMAL, width=entry_width-18)
        self.code_entry.grid(row=3, column=2, columnspan=2, pady=(0, 10), ipady=4, sticky='ew')
        self.code_entry.insert(0, self.product_data.get('product_code', '')) # Populate

        # Category
        tk.Label(right_frame, text="Category:", font=FONT_SMALL, bg=CARD_BG).grid(row=4, column=0, **form_grid_options)
        category_names = sorted(list(self.categories_dict.keys())) # Sort for combobox
        self.category_combo = ttk.Combobox(right_frame, values=category_names, state="readonly", width=entry_width-2, style='TCombobox')
        self.category_combo.grid(row=5, column=0, columnspan=2, pady=(0, 10), ipady=4, sticky='ew')
        try: # Set current category
            current_category = self.product_data.get('category_name', '')
            if current_category in category_names:
                self.category_combo.set(current_category)
        except Exception as e: print(f"Error setting category combo: {e}"); pass

        # Purchase Price
        tk.Label(right_frame, text="Purchase Price:", font=FONT_SMALL, bg=CARD_BG).grid(row=6, column=0, **form_grid_options)
        self.purchase_price_entry = ttk.Entry(right_frame, font=FONT_NORMAL, width=entry_width-2)
        self.purchase_price_entry.grid(row=7, column=0, columnspan=2, pady=(0, 10), ipady=4, sticky='ew')
        self.purchase_price_entry.insert(0, f"{self.product_data.get('purchase_price', 0.0):.2f}") # Populate

        # Selling Price
        tk.Label(right_frame, text="Selling Price:", font=FONT_SMALL, bg=CARD_BG).grid(row=6, column=2, **form_grid_options)
        self.selling_price_entry = ttk.Entry(right_frame, font=FONT_NORMAL, width=entry_width-18)
        self.selling_price_entry.grid(row=7, column=2, columnspan=2, pady=(0, 10), ipady=4, sticky='ew')
        self.selling_price_entry.insert(0, f"{self.product_data.get('selling_price', 0.0):.2f}") # Populate

        # --- Stock Adjustment ---
        current_stock = self.product_data.get('stocks', 0)
        tk.Label(right_frame, text=f"Current Stock: {current_stock}", font=FONT_SMALL_BOLD, bg=CARD_BG).grid(row=8, column=0, columnspan=4, pady=(10,0), sticky='w', padx=5)

        tk.Label(right_frame, text="Add Stock:", font=FONT_SMALL, bg=CARD_BG).grid(row=9, column=0, **form_grid_options)
        self.add_stock_entry = ttk.Entry(right_frame, font=FONT_NORMAL, width=15)
        self.add_stock_entry.grid(row=10, column=0, padx=5, pady=(0,20), ipady=4, sticky='w')

        tk.Label(right_frame, text="Reduce Stock:", font=FONT_SMALL, bg=CARD_BG).grid(row=9, column=1, **form_grid_options)
        self.reduce_stock_entry = ttk.Entry(right_frame, font=FONT_NORMAL, width=15)
        self.reduce_stock_entry.grid(row=10, column=1, padx=5, pady=(0,20), ipady=4, sticky='w')
        # Leave columns 2, 3 empty in this row

        # Make columns expand
        right_frame.grid_columnconfigure((0,1,2,3), weight=1)

        # --- Bottom Buttons (NOW INCLUDED) ---
        button_frame = tk.Frame(main_frame, bg=CARD_BG)
        button_frame.pack(side="bottom", fill="x", padx=20, pady=(0, 20))

        exit_btn = ttk.Button(button_frame, text="Exit", command=self.destroy, style='TButton')
        exit_btn.pack(side="right", padx=(10, 0))

        save_btn = ttk.Button(button_frame, text="Save Changes", command=self.save_changes, style='TButton')
        save_btn.pack(side="right") # THIS WAS THE MISSING BUTTON

    def load_and_display_current_image(self):
        """Loads the existing product image, if available."""
        relative_path = self.product_data.get('image_url')
        if not relative_path:
             print("No existing image URL found for product.")
             return # No image set for this product

        full_path = os.path.join("assets", relative_path)
        print(f"Attempting to load existing image: {full_path}")

        if not os.path.exists(full_path):
            print(f"Warning: Existing image not found at {full_path}")
            self.image_label.config(text="❓", font=("Arial", 60), compound="center")
            return

        try:
            img = Image.open(full_path)
            img.thumbnail((250, 250))
            self.current_image_tk = ImageTk.PhotoImage(img) # Store reference
            self.image_label.config(image=self.current_image_tk, text="", compound="image")
        except Exception as e:
            print(f"Error loading existing image: {e}")
            self.image_label.config(text="⚠️", font=("Arial", 60), compound="center")


    def choose_image(self):
        """Opens file dialog to choose a NEW image and displays preview."""
        file_path = filedialog.askopenfilename(
            title="Select New Product Image",
            filetypes=[("Image Files", "*.png *.jpg *.jpeg *.gif *.bmp")]
        )
        if not file_path: return

        self.image_path_source = file_path # Store the SOURCE path of the NEW image
        print(f"New image selected: {self.image_path_source}")

        try:
            img = Image.open(file_path)
            img.thumbnail((250, 250))
            self.preview_image = ImageTk.PhotoImage(img) # Reference for the preview
            self.image_label.config(image=self.preview_image, text="", compound="image")
            # If a new image is selected, we need to mark that it will be copied,
            # so image_path_for_db will be updated during save.
            # No explicit reset needed here, as image_path_source presence dictates copy.
        except Exception as e:
            messagebox.showerror("Image Error", f"Could not load image:\n{e}")
            self.image_path_source = None # Clear source if load failed
            # Revert to current image if error
            self.load_and_display_current_image()

    def copy_image_to_assets(self, product_code):
        """Copies the NEWLY chosen image to assets/products."""
        if not self.image_path_source:
            return None # No new image was chosen

        target_dir = os.path.join("assets", "products")
        os.makedirs(target_dir, exist_ok=True)

        base_filename = os.path.basename(self.image_path_source)
        _, file_extension = os.path.splitext(base_filename)

        # Ensure unique filename, preferably using the product code
        if product_code:
             safe_filename = f"{product_code}{file_extension}"
        else:
             # Fallback if product_code is somehow empty
             safe_filename = f"product_{self.product_id}_{os.urandom(4).hex()}{file_extension}"

        destination_path_full = os.path.join(target_dir, safe_filename)
        # Relative path for DB (e.g., products/HP-1001.jpg)
        relative_path_for_db = os.path.join("products", safe_filename).replace("\\", "/")

        try:
            shutil.copy2(self.image_path_source, destination_path_full)
            print(f"New image copied to: {destination_path_full}")
            return relative_path_for_db
        except Exception as e:
            messagebox.showerror("File Copy Error", f"Could not copy new image file:\n{e}")
            return None


    def save_changes(self):
        """Gathers data, validates, calculates new stock, updates DB."""
        # 1. Gather Data
        name = self.name_entry.get().strip()
        code = self.code_entry.get().strip()
        category_name = self.category_combo.get()
        brand_name = self.brand_combo.get()
        purchase_price_str = self.purchase_price_entry.get().strip()
        selling_price_str = self.selling_price_entry.get().strip()
        add_stock_str = self.add_stock_entry.get().strip()
        reduce_stock_str = self.reduce_stock_entry.get().strip()

        # 2. Validate Data
        if not all([name, code, category_name, brand_name, purchase_price_str, selling_price_str]):
            messagebox.showerror("Validation Error", "Product Name, Code, Category, Brand, and Prices are required.")
            return

        try:
            purchase_price = float(purchase_price_str)
            selling_price = float(selling_price_str)
            if purchase_price < 0 or selling_price < 0:
                 raise ValueError("Prices cannot be negative.")

            add_stock = int(add_stock_str) if add_stock_str else 0
            reduce_stock = int(reduce_stock_str) if reduce_stock_str else 0
            if add_stock < 0 or reduce_stock < 0:
                raise ValueError("Stock adjustments cannot be negative.")

        except ValueError as e:
            messagebox.showerror("Validation Error", f"Invalid number format:\n{e}")
            return

        # Get IDs
        category_id = self.categories_dict.get(category_name)
        brand_id = self.brands_dict.get(brand_name)
        if category_id is None or brand_id is None:
             messagebox.showerror("Validation Error", "Selected Brand or Category is invalid.")
             return

        # 3. Calculate New Stock Level
        current_stock = self.product_data.get('stocks', 0)
        new_stock_level = current_stock + add_stock - reduce_stock
        if new_stock_level < 0:
            # message set to 'warning', but we allow setting to 0 to prevent negative stock
            messagebox.showwarning("Stock Warning", f"Reducing stock by {reduce_stock} would result in negative inventory ({new_stock_level}). Setting stock to 0.")
            new_stock_level = 0

        # 4. Handle Image (Copy if a *new* one was chosen, otherwise keep existing)
        final_image_path_for_db = self.image_path_for_db # Start with the path already in DB

        if self.image_path_source: # If a NEW image was selected via "Choose New File"
            copied_path = self.copy_image_to_assets(code) # Attempt to copy new image
            if copied_path is None:
                 messagebox.showerror("Image Error", "Failed to process the new image. Changes not saved.")
                 return
            final_image_path_for_db = copied_path # Use the path of the newly copied image


        # 5. Update Database
        success, message = db.update_product(
            self.product_id, name, code, category_id, brand_id,
            purchase_price, selling_price, new_stock_level,
            final_image_path_for_db # This will be None, old, or new image path
        )

        # 6. Feedback and Refresh
        if success:
            messagebox.showinfo("Success", message)
            self.parent_frame.load_products() # Refresh inventory
            self.destroy()
        else:
            messagebox.showerror("Database Error", message)