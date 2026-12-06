import tkinter as tk
from tkinter import ttk, font
from tkcalendar import DateEntry
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import database as db
from datetime import date, timedelta
from matplotlib import pyplot as plt

# --- Constants defined OUTSIDE the class ---
PRIMARY_COLOR = "#00796B"
SECONDARY_COLOR = "#004D40"
SIDEBAR_FG = "#FFFFFF"
CONTENT_BG = "#F5F5F5"
CARD_BG = "#FFFFFF"
FONT_PRIMARY = "#333333"
FONT_SECONDARY = "#666666"
BORDER = "#E0E0E0"
BLUE_LIGHT = "#E3F2FD"
BLUE_DARK = "#1E88E5"
RED_LIGHT = "#FFEBEE"
RED_DARK = "#D32F2F"
BAR_RED = "#D32F2F"
BAR_ORANGE = "#EF6C00"
BAR_YELLOW = "#FDD835"
BAR_GREEN_LIGHT = "#66BB6A"
BAR_GREEN_DARK = "#388E3C"

FONT_BOLD_LARGE = ("Arial", 18, "bold")
FONT_BOLD_MEDIUM = ("Arial", 14, "bold")
FONT_BOLD_NORMAL = ("Arial", 12, "bold")
FONT_NORMAL = ("Arial", 12)
FONT_SMALL = ("Arial", 10)
FONT_SMALL_BOLD = ("Arial", 10, "bold")
FONT_ICON = ("Arial", 24)
# --- End Constants ---

class DashboardFrame(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=CONTENT_BG)
        self.controller = controller

        self.grid_rowconfigure(3, weight=1)
        self.grid_rowconfigure(5, weight=1)
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.grid_columnconfigure(2, weight=1)

        title_frame = tk.Frame(self, bg=CONTENT_BG)
        title_frame.grid(row=1, column=0, columnspan=3, sticky="w", padx=20, pady=(10, 5))
        overview_title = tk.Label(title_frame, text="Over View", font=FONT_BOLD_LARGE, bg=CONTENT_BG, fg=FONT_PRIMARY)
        overview_title.pack(side=tk.LEFT)
        refresh_btn = tk.Button(
            title_frame, text="\U0001F504 Refresh", font=FONT_SMALL_BOLD, relief=tk.FLAT,
            bg=BLUE_DARK, fg="white", activebackground="#1565C0", activeforeground="white",
            command=self.load_dashboard_data
        )
        refresh_btn.pack(side=tk.LEFT, padx=20)

        cards_frame = tk.Frame(self, bg=CONTENT_BG)
        cards_frame.grid(row=2, column=0, columnspan=3, sticky="ew", padx=15)
        self.overview_labels = {}
        self.create_overview_card(cards_frame, "\U0001F4E6", "...", "Total Products", BLUE_LIGHT, BLUE_DARK)
        self.create_overview_card(cards_frame, "\U0001F4E6", "...", "Total Stocks", BLUE_LIGHT, BLUE_DARK)
        self.create_overview_card(cards_frame, "\U000026A0", "...", "Running Low", RED_LIGHT, RED_DARK)
        self.create_overview_card(cards_frame, "\U0000274C", "...", "Out of Stocks", RED_LIGHT, RED_DARK)

        self.create_report_panel()
        self.create_inventory_values_card()
        self.create_inventory_health_card()

        top_5_title = tk.Label(self, text="Top 5 Products (by Stock)", font=FONT_BOLD_LARGE, bg=CONTENT_BG, fg=FONT_PRIMARY)
        top_5_title.grid(row=4, column=0, columnspan=2, sticky="w", padx=20, pady=(20, 5))
        self.create_top_5_list_card()

        self.load_dashboard_data()

    def create_overview_card(self, parent, icon_text, number, text, icon_bg, icon_fg):
        card = tk.Frame(parent, bg=CARD_BG, highlightthickness=1, highlightbackground=BORDER)
        col_index = parent.grid_size()[0]
        card.grid(row=0, column=col_index, sticky="ew", padx=5, pady=5)
        parent.grid_columnconfigure(col_index, weight=1)

        icon_bg_frame = tk.Frame(card, bg=icon_bg, width=60, height=60)
        icon_bg_frame.pack(side=tk.LEFT, padx=15, pady=15)
        icon_bg_frame.pack_propagate(False)
        icon_label = tk.Label(icon_bg_frame, text=icon_text, font=FONT_ICON, bg=icon_bg, fg=icon_fg)
        icon_label.pack(expand=True)

        text_frame = tk.Frame(card, bg=CARD_BG)
        text_frame.pack(side=tk.LEFT, padx=10, pady=15, anchor="w")

        number_label = tk.Label(text_frame, text=str(number), font=FONT_BOLD_LARGE, bg=CARD_BG, fg=FONT_PRIMARY)
        number_label.pack(anchor="w")
        text_label = tk.Label(text_frame, text=text, font=FONT_NORMAL, bg=CARD_BG, fg=FONT_SECONDARY)
        text_label.pack(anchor="w")

        # Use a reliable key based on the text
        label_key = text.lower().replace(" ", "_").replace("(", "").replace(")", "")
        self.overview_labels[label_key] = number_label

        return number_label # Still return for consistency if needed elsewhere


    def create_report_panel(self):
        frame = tk.Frame(self, bg=CARD_BG, highlightthickness=1, highlightbackground=BORDER)
        frame.grid(row=3, column=0, sticky="nsew", padx=(20, 5), pady=10)

        header_frame = tk.Frame(frame, bg=CARD_BG)
        header_frame.pack(fill=tk.X, padx=15, pady=10)
        tk.Label(header_frame, text="Report", font=FONT_BOLD_MEDIUM, bg=CARD_BG, fg=FONT_PRIMARY).pack(side=tk.LEFT)

        date_frame = tk.Frame(frame, bg=CARD_BG)
        date_frame.pack(fill="x", padx=15, pady=5)

        tk.Label(date_frame, text="From:", bg=CARD_BG, font=FONT_SMALL).pack(side="left", padx=(0, 5))
        self.start_date_entry = DateEntry(
            date_frame, width=12, background=SECONDARY_COLOR, foreground='white',
            borderwidth=2, date_pattern='yyyy-mm-dd', font=FONT_SMALL
        )
        self.start_date_entry.pack(side="left")

        tk.Label(date_frame, text="To:", bg=CARD_BG, font=FONT_SMALL).pack(side="left", padx=(10, 5))
        self.end_date_entry = DateEntry(
            date_frame, width=12, background=SECONDARY_COLOR, foreground='white',
            borderwidth=2, date_pattern='yyyy-mm-dd', font=FONT_SMALL
        )
        self.end_date_entry.pack(side="left")

        today = date.today()
        start_of_month = today.replace(day=1)
        self.start_date_entry.set_date(start_of_month)
        self.end_date_entry.set_date(today)

        run_btn = tk.Button(
            frame, text="Apply Filter", font=FONT_SMALL_BOLD, relief=tk.FLAT,
            bg=BLUE_DARK, fg="white", activebackground="#1565C0", activeforeground="white",
            command=self.load_dashboard_data
         )
        run_btn.pack(pady=10)

    def create_inventory_values_card(self):
        frame = tk.Frame(self, bg=CARD_BG, highlightthickness=1, highlightbackground=BORDER)
        frame.grid(row=3, column=1, sticky="nsew", padx=5, pady=10)

        tk.Label(frame, text="Inventory Values", font=FONT_BOLD_MEDIUM, bg=CARD_BG, fg=FONT_PRIMARY).pack(anchor="w", padx=15, pady=10)

        content_frame = tk.Frame(frame, bg=CARD_BG)
        content_frame.pack(pady=10, padx=10, fill=tk.BOTH, expand=True)

        self.pie_fig = Figure(figsize=(2.5, 2.5), dpi=100)
        self.pie_ax = self.pie_fig.add_subplot(111)
        self.pie_fig.patch.set_facecolor(CARD_BG)

        self.pie_canvas_widget = FigureCanvasTkAgg(self.pie_fig, master=content_frame)
        self.pie_canvas_widget.get_tk_widget().pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        legend_frame = tk.Frame(content_frame, bg=CARD_BG)
        legend_frame.pack(side=tk.LEFT, padx=10, anchor="w")

        tk.Label(legend_frame, text="In Stock Units", font=FONT_SMALL, bg=CARD_BG).pack(anchor="w")
        self.in_stock_units_label = tk.Label(legend_frame, text="...", font=FONT_SMALL_BOLD, bg=CARD_BG)
        self.in_stock_units_label.pack(anchor="w")
        self.in_stock_pct_label = tk.Label(legend_frame, text="...", font=FONT_SMALL_BOLD, bg=CARD_BG, fg=BAR_GREEN_DARK)
        self.in_stock_pct_label.pack(anchor="w", pady=(0, 10))

        tk.Label(legend_frame, text="Low Stock Units", font=FONT_SMALL, bg=CARD_BG).pack(anchor="w")
        self.low_stock_units_label = tk.Label(legend_frame, text="...", font=FONT_SMALL_BOLD, bg=CARD_BG)
        self.low_stock_units_label.pack(anchor="w")
        self.low_stock_pct_label = tk.Label(legend_frame, text="...", font=FONT_SMALL_BOLD, bg=CARD_BG, fg=BAR_ORANGE)
        self.low_stock_pct_label.pack(anchor="w", pady=(0, 10))

        tk.Label(legend_frame, text="Out of Stock Items", font=FONT_SMALL_BOLD, bg=CARD_BG, fg=RED_DARK).pack(anchor="w", pady=(10,0))
        self.out_of_stock_items_label = tk.Label(legend_frame, text="...", font=FONT_SMALL_BOLD, bg=CARD_BG, fg=RED_DARK)
        self.out_of_stock_items_label.pack(anchor="w")

    def create_inventory_health_card(self):
        frame = tk.Frame(self, bg=CARD_BG, highlightthickness=1, highlightbackground=BORDER)
        frame.grid(row=3, column=2, rowspan=3, sticky="nsew", padx=(5, 20), pady=10)

        tk.Label(frame, text="Inventory Health", font=FONT_BOLD_MEDIUM, bg=CARD_BG, fg=FONT_PRIMARY).pack(anchor="w", padx=15, pady=10)

        self.bar_fig = Figure(figsize=(4, 6), dpi=100)
        self.bar_ax = self.bar_fig.add_subplot(111)
        self.bar_fig.patch.set_facecolor(CARD_BG)

        self.bar_canvas_widget = FigureCanvasTkAgg(self.bar_fig, master=frame)
        self.bar_canvas_widget.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=10, pady=5)

    def create_top_5_list_card(self):
        frame = tk.Frame(self, bg=CARD_BG, highlightthickness=1, highlightbackground=BORDER)
        frame.grid(row=5, column=0, columnspan=2, sticky="nsew", padx=(20, 5), pady=(0, 10))

        self.top_products_labels = []
        for i in range(5):
            lbl = tk.Label(frame, text=f"{i+1}. ...", font=FONT_NORMAL, bg=CARD_BG, anchor="w")
            lbl.pack(fill=tk.X, padx=20, pady=5)
            self.top_products_labels.append(lbl)

    def load_dashboard_data(self):
        print("UI: Loading dashboard data...")
        try:
            start_date_obj = self.start_date_entry.get_date()
            end_date_obj = self.end_date_entry.get_date()
            # Ensure end date includes the full day for SQL BETWEEN
            # If using >= start AND < end+1, use timedelta(days=1)
            # If using BETWEEN start AND end, no adjustment needed if dates are date type
            # Assuming DB function handles dates correctly now
        except Exception as e:
            print(f"Error getting dates: {e}")
            start_date_obj = date.today().replace(day=1)
            end_date_obj = date.today()

        overview_data = db.get_dashboard_overview(start_date_obj, end_date_obj) # Pass date objects
        if self.overview_labels: # Check if labels exist
             # Use .get() with default for safety
            self.overview_labels.get('total_products', tk.Label()).config(text=str(overview_data.get('total_products', 0)))
            self.overview_labels.get('total_stocks', tk.Label()).config(text=str(overview_data.get('total_stocks', 0)))
            self.overview_labels.get('running_low', tk.Label()).config(text=str(overview_data.get('low_stock', 0)))
            self.overview_labels.get('out_of_stocks', tk.Label()).config(text=str(overview_data.get('out_of_stock', 0)))


        health_data = db.get_inventory_health()
        self.bar_ax.clear()
        if health_data:
            products = [item['name'][:25] + '...' if len(item['name']) > 25 else item['name'] for item in health_data]
            stocks = [item['stocks'] for item in health_data]
            colors = []
            for s in stocks:
                if s == 0: colors.append(BAR_RED)
                elif s <= 10: colors.append(BAR_ORANGE)
                elif s <= 30: colors.append(BAR_YELLOW)
                elif s <= 70: colors.append(BAR_GREEN_LIGHT)
                else: colors.append(BAR_GREEN_DARK)
            self.bar_ax.barh(products, stocks, color=colors, height=0.6)
            self.bar_ax.set_xlabel("Stock Level", fontsize=9)
            self.bar_ax.tick_params(axis='y', labelsize=8)
            self.bar_ax.tick_params(axis='x', labelsize=8)
            self.bar_ax.spines['top'].set_visible(False)
            self.bar_ax.spines['right'].set_visible(False)
            self.bar_ax.xaxis.grid(True, linestyle='--', which='major', color='grey', alpha=.5)
        else:
            self.bar_ax.text(0.5, 0.5, "No Data", horizontalalignment='center', verticalalignment='center', transform=self.bar_ax.transAxes, fontsize=12)
        self.bar_fig.tight_layout(pad=1.5)
        self.bar_canvas_widget.draw()

        top_products = db.get_top_5_products_by_stock()
        for i in range(5):
            if i < len(self.top_products_labels): # Check list bounds
                if i < len(top_products):
                    name = top_products[i]['name']
                    display_name = name[:40] + '...' if len(name) > 40 else name
                    self.top_products_labels[i].config(text=f"{i+1}. {display_name} ({top_products[i]['stocks']} units)")
                else:
                    self.top_products_labels[i].config(text=f"{i+1}. -")

        pie_data = db.get_stock_distribution()
        self.pie_ax.clear()
        labels = ['In Stock (>10)', 'Low Stock (1-10)', 'Out of Stock (Items)']
        sizes = [
            pie_data.get('in_stock', 0) or 0,
            pie_data.get('low_stock', 0) or 0,
            pie_data.get('out_of_stock_count', 0) or 0
        ]
        total_items_for_pie = sum(sizes)

        # Update legend labels safely using .get()
        self.in_stock_units_label.config(text=f"{sizes[0]}")
        self.low_stock_units_label.config(text=f"{sizes[1]}")
        self.out_of_stock_items_label.config(text=f"{sizes[2]}")
        self.in_stock_pct_label.config(text=f"{(sizes[0]/total_items_for_pie * 100):.0f}%" if total_items_for_pie > 0 else "0%")
        self.low_stock_pct_label.config(text=f"{(sizes[1]/total_items_for_pie * 100):.0f}%" if total_items_for_pie > 0 else "0%")

        if total_items_for_pie == 0:
            self.pie_ax.text(0.5, 0.5, "No Data", horizontalalignment='center', verticalalignment='center', fontsize=10)
        else:
            colors = [BAR_GREEN_DARK, BAR_ORANGE, BAR_RED]
            explode = [0, 0, 0.1 if sizes[2] > 0 else 0]
            # Use try-except for pie chart drawing as it can be sensitive
            try:
                self.pie_ax.pie(
                    sizes, labels=None, autopct='%1.0f%%', pctdistance=0.85,
                    startangle=90, colors=colors, explode=explode,
                    textprops={'fontsize': 8, 'color': 'white'}
                )
                center_circle = plt.Circle((0,0),0.70,fc=CARD_BG)
                self.pie_ax.add_artist(center_circle)
            except Exception as pie_error:
                print(f"Error drawing pie chart: {pie_error}")
                self.pie_ax.text(0.5, 0.5, "Chart Error", ha='center', va='center', fontsize=10)


        self.pie_ax.axis('equal')
        self.pie_fig.tight_layout(pad=0.5)
        self.pie_canvas_widget.draw()

        print("UI: Dashboard data loaded and displayed.")