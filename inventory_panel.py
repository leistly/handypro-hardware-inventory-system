# inventory_panel.py

import tkinter as tk
from tkinter import ttk, messagebox
import database as db
import os
from PIL import Image, ImageTk

try:
    from dashboard_panel import (
        CONTENT_BG, CARD_BG, BORDER, PRIMARY_COLOR, SECONDARY_COLOR,
        FONT_BOLD_NORMAL, FONT_NORMAL, FONT_SMALL
    )
except ImportError:
    # Fallback basic styles
    CONTENT_BG="#F0F0F0"; CARD_BG="white"; BORDER="#CCCCCC"; PRIMARY_COLOR="#00796B"; SECONDARY_COLOR="#004D40"
    FONT_BOLD_NORMAL=("Arial", 12, "bold"); FONT_NORMAL=("Arial", 12); FONT_SMALL=("Arial", 10)

# --- Import BOTH modal classes ---
from product_modals import AddProductModal, EditProductModal # <-- Add EditProductModal


class ProductInventoryFrame(tk.Frame):
    # ... (init, filter frame, treeview frame code remains the same) ...
    def __init__(self, parent, controller):
        super().__init__(parent, bg=CONTENT_BG)
        self.controller = controller
        self.image_references = {}

        # --- Filter Frame ---
        # (Same as before)
        filter_frame = tk.Frame(self, bg=CONTENT_BG)
        filter_frame.pack(fill="x", padx=10, pady=10)
        try: category_list = ["All Categories"] + db.get_category_names()
        except: category_list = ["All Categories"]
        try: brand_list = ["All Brands"] + db.get_brand_names()
        except: brand_list = ["All Brands"]
        stocks = ["All", "Out of Stock (0)","Low Stock (1-10)", "11-50", "51-100", "100+"]
        prices = ["All", "₱0 - ₱500", "₱501 - ₱1000", "₱1001 - ₱5000", "₱5000+"]
        ttk.Label(filter_frame, text="Categories", font=FONT_SMALL, background=CONTENT_BG).grid(row=0, column=0, padx=5, sticky='w')
        self.category_combo = ttk.Combobox(filter_frame, values=category_list, state="readonly", width=20, style='TCombobox')
        self.category_combo.grid(row=1, column=0, padx=5, pady=2); self.category_combo.current(0)
        ttk.Label(filter_frame, text="Brands", font=FONT_SMALL, background=CONTENT_BG).grid(row=0, column=1, padx=5, sticky='w')
        self.brand_combo = ttk.Combobox(filter_frame, values=brand_list, state="readonly", width=20, style='TCombobox')
        self.brand_combo.grid(row=1, column=1, padx=5, pady=2); self.brand_combo.current(0)
        ttk.Label(filter_frame, text="Stocks", font=FONT_SMALL, background=CONTENT_BG).grid(row=0, column=2, padx=5, sticky='w')
        self.stock_combo = ttk.Combobox(filter_frame, values=stocks, state="readonly", width=15, style='TCombobox')
        self.stock_combo.grid(row=1, column=2, padx=5, pady=2); self.stock_combo.current(0)
        ttk.Label(filter_frame, text="Price", font=FONT_SMALL, background=CONTENT_BG).grid(row=0, column=3, padx=5, sticky='w')
        self.price_combo = ttk.Combobox(filter_frame, values=prices, state="readonly", width=15, style='TCombobox')
        self.price_combo.grid(row=1, column=3, padx=5, pady=2); self.price_combo.current(0)
        filter_button = ttk.Button(filter_frame, text="Apply Filters", command=self.load_products, style='TButton')
        filter_button.grid(row=1, column=4, padx=10, sticky='e')

        # --- Treeview Frame ---
        # (Same as before)
        tree_container = tk.Frame(self, bg=CONTENT_BG)
        tree_container.pack(fill="both", expand=True, padx=10, pady=(0,10))
        tree_outer_frame = tk.Frame(tree_container, bd=1, relief="solid", highlightbackground=BORDER, highlightthickness=1)
        tree_outer_frame.pack(fill="both", expand=True)
        tree_frame = tk.Frame(tree_outer_frame, bg=CARD_BG)
        tree_frame.pack(fill="both", expand=True)
        columns = ("image", "code", "name", "category", "brand", "purchase_price", "selling_price", "stocks")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings", style="Treeview")
        self.tree.heading("image", text="Image")
        self.tree.heading("code", text="Product Code", anchor='w')
        # ... other headings ...
        self.tree.heading("stocks", text="Stocks", anchor='center')
        self.tree.column("image", width=60, stretch=False, anchor='center')
        self.tree.column("code", width=120, stretch=False)
        # ... other columns ...
        self.tree.column("stocks", width=80, stretch=False, anchor='center')
        style = ttk.Style() # Get style object
        style.configure("Treeview", rowheight=50) # Set row height
        self.tree.tag_configure('oddrow', background='#E8F5E9')
        self.tree.tag_configure('evenrow', background=CARD_BG)
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.tree.pack(side="left", fill="both", expand=True)


        # --- Action Buttons Frame ---
        # (Same as before, commands point to correct methods)
        action_frame = tk.Frame(self, bg=CONTENT_BG)
        action_frame.pack(fill="x", padx=10, pady=5)
        btn_style_kwargs = {"style": "TButton", "padding": (10, 5)}
        self.add_button = ttk.Button(action_frame, text="➕ Add New", command=self.open_add_product_modal, **btn_style_kwargs)
        self.add_button.pack(side="left", padx=5)
        self.edit_button = ttk.Button(action_frame, text="✏️ Edit Selected", command=self.open_edit_product_modal, **btn_style_kwargs) # Command updated
        self.edit_button.pack(side="left", padx=5)
        self.delete_button = ttk.Button(action_frame, text="🗑️ Delete Selected", command=self.delete_selected, **btn_style_kwargs)
        self.delete_button.pack(side="left", padx=5)


        self.load_products()

    def load_products(self):
        # (Same as before)
        print("Inventory: Loading products...")
        self.image_references.clear()
        for item in self.tree.get_children(): self.tree.delete(item)
        products = db.get_products()
        for i, prod in enumerate(products):
            tag = 'evenrow' if i % 2 == 0 else 'oddrow'
            product_id = prod.get('product_id')
            if product_id is None: continue
            img_tk = None
            relative_image_path = prod.get('image_url')
            if relative_image_path:
                full_image_path = os.path.join("assets", relative_image_path)
                try:
                    if os.path.exists(full_image_path):
                        img = Image.open(full_image_path)
                        img.thumbnail((40, 40))
                        img_tk = ImageTk.PhotoImage(img)
                        self.image_references[product_id] = img_tk
                    else: print(f"Warning: Img not found {full_image_path}")
                except Exception as e: print(f"Error loading img {full_image_path}: {e}")
            values = (
                "", # Image placeholder
                prod.get('product_code', ''), prod.get('name', ''),
                prod.get('category_name', ''), prod.get('brand_name', ''),
                f"₱{prod.get('purchase_price', 0):.2f}", f"₱{prod.get('selling_price', 0):.2f}",
                prod.get('stocks', 0)
            )
            self.tree.insert("", "end", iid=product_id, values=values, tags=(tag,))
            if img_tk:
                self.tree.item(product_id, image=img_tk) # Set image


    def get_selected_product_id(self):
        # (Same as before)
        try:
            selected_item_iid = self.tree.focus()
            if not selected_item_iid:
                messagebox.showwarning("No Selection", "Please select a product first.")
                return None
            return int(selected_item_iid)
        except Exception as e: print(f"Error getting selected ID: {e}"); return None

    def open_add_product_modal(self):
        # (Same as before)
        add_window = AddProductModal(self)
        add_window.grab_set()
        add_window.wait_window()

    # --- UPDATED: This method now creates the Edit modal ---
    def open_edit_product_modal(self):
        """Opens the 'Edit Product' pop-up window for the selected product."""
        selected_id = self.get_selected_product_id()
        if selected_id:
            # Create and show the EditProductModal
            edit_window = EditProductModal(self, selected_id) # Pass self and ID
            edit_window.grab_set() # Make it modal
            edit_window.wait_window() # Wait for it to close

    def delete_selected(self):
        # (Same as before)
        product_id = self.get_selected_product_id()
        if product_id:
            product_values = self.tree.item(product_id, 'values')
            product_name = product_values[2] if len(product_values) > 2 else f"ID {product_id}"
            if messagebox.askyesno("Confirm Delete", f"Delete '{product_name}'?"):
                if db.delete_product(product_id):
                    messagebox.showinfo("Success", f"'{product_name}' deleted.")
                    self.load_products()
                else:
                    messagebox.showerror("Error", f"Failed to delete '{product_name}'.")