# dashboard.py

import tkinter as tk
import db_handler
import datetime  # Required for date logic
import calendar  # Required for building the calendar

class DashboardApp:
    """
    This class creates the design for the HANDYPRO Dashboard
    using Tkinter, now with a multi-level interactive calendar
    (Date, Month, and Year selection).
    """
    
    # --- Color Palette (same as before) ---
    COLOR_SIDEBAR_BG = "#00796B"
    COLOR_SIDEBAR_ACCENT = "#004D40"
    COLOR_SIDEBAR_FG = "#FFFFFF"
    COLOR_CONTENT_BG = "#F5F5F5"
    COLOR_CARD_BG = "#FFFFFF"
    COLOR_FONT_PRIMARY = "#333333"
    COLOR_FONT_SECONDARY = "#666666"
    COLOR_BORDER = "#E0E0E0"
    COLOR_BLUE_LIGHT = "#E3F2FD"
    COLOR_BLUE_DARK = "#1E88E5"
    COLOR_RED_LIGHT = "#FFEBEE"
    COLOR_RED_DARK = "#D32F2F"
    COLOR_BAR_RED = "#D32F2F"
    COLOR_BAR_ORANGE = "#EF6C00"
    COLOR_BAR_YELLOW = "#FDD835"
    COLOR_BAR_GREEN_LIGHT = "#66BB6A"
    COLOR_BAR_GREEN_DARK = "#388E3C"
    
    # --- Fonts (same as before) ---
    FONT_BOLD_LARGE = ("Arial", 18, "bold")
    FONT_BOLD_MEDIUM = ("Arial", 14, "bold")
    FONT_BOLD_NORMAL = ("Arial", 12, "bold")
    FONT_NORMAL = ("Arial", 12)
    FONT_SMALL = ("Arial", 10)
    FONT_SMALL_BOLD = ("Arial", 10, "bold")
    FONT_ICON = ("Arial", 24)

    def __init__(self, root):
        """Initialize the app and create all widgets."""
        self.root = root
        self.root.title("HANDYPRO Dashboard")
        self.root.geometry("1400x900")
        self.root.configure(bg=self.COLOR_CONTENT_BG)
        
        self.nav_buttons = []
        
        # --- Calendar State Variables ---
        self.current_date = datetime.date.today()
        self.selected_dates = set()
        self.calendar_view_mode = "month" # "month", "year", or "decade"
        
        # Dictionaries to store references to clickable buttons
        self.date_buttons = {} 
        self.month_buttons = {}
        self.year_buttons = {}

        # --- Create Main Layout ---
        self.create_sidebar()
        self.create_content_area()
        
        # --- Load data on startup ---
        self.load_data()
        
        # --- Draw calendar on startup ---
        self.draw_calendar()

    def create_sidebar(self):
        # This method is unchanged
        sidebar_frame = tk.Frame(self.root, bg=self.COLOR_SIDEBAR_BG, width=220)
        sidebar_frame.pack(side=tk.LEFT, fill=tk.Y)
        sidebar_frame.pack_propagate(False)
        admin_frame = tk.Frame(sidebar_frame, bg=self.COLOR_SIDEBAR_BG)
        admin_frame.pack(pady=30, padx=20)
        admin_icon = tk.Label(admin_frame, text="\U0001F464", font=("Arial", 60), bg=self.COLOR_SIDEBAR_BG, fg=self.COLOR_SIDEBAR_FG)
        admin_icon.pack()
        admin_label = tk.Label(admin_frame, text="Admin", font=self.FONT_BOLD_MEDIUM, bg=self.COLOR_SIDEBAR_BG, fg=self.COLOR_SIDEBAR_FG)
        admin_label.pack()
        btn_kwargs = {"bg": self.COLOR_SIDEBAR_BG, "fg": self.COLOR_SIDEBAR_FG, "font": self.FONT_BOLD_NORMAL, "relief": tk.FLAT, "anchor": "w", "padx": 20, "pady": 12, "activebackground": self.COLOR_SIDEBAR_ACCENT, "activeforeground": self.COLOR_SIDEBAR_FG}
        dashboard_btn = tk.Button(sidebar_frame, text="Dashboard", **btn_kwargs, command=lambda: self.on_nav_click(dashboard_btn))
        dashboard_btn.pack(fill=tk.X, pady=5)
        self.nav_buttons.append(dashboard_btn)
        inventory_btn = tk.Button(sidebar_frame, text="Inventory", **btn_kwargs, command=lambda: self.on_nav_click(inventory_btn))
        inventory_btn.pack(fill=tk.X, pady=5)
        self.nav_buttons.append(inventory_btn)
        dashboard_btn.config(bg=self.COLOR_SIDEBAR_ACCENT)
        logout_btn = tk.Button(sidebar_frame, text="Logout", **btn_kwargs)
        logout_btn.pack(side=tk.BOTTOM, fill=tk.X, pady=20)

    def on_nav_click(self, clicked_btn):
        # This method is unchanged
        for btn in self.nav_buttons:
            btn.config(bg=self.COLOR_SIDEBAR_BG)
        clicked_btn.config(bg=self.COLOR_SIDEBAR_ACCENT)

    def create_content_area(self):
        # This method is unchanged (it calls the updated calendar method)
        content_frame = tk.Frame(self.root, bg=self.COLOR_CONTENT_BG)
        content_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        content_frame.grid_rowconfigure(3, weight=1)
        content_frame.grid_rowconfigure(5, weight=0)
        content_frame.grid_columnconfigure(0, weight=1)
        content_frame.grid_columnconfigure(1, weight=1)
        content_frame.grid_columnconfigure(2, weight=1)
        header_frame = tk.Frame(content_frame, bg=self.COLOR_CONTENT_BG)
        header_frame.grid(row=0, column=0, columnspan=3, sticky="ew", padx=20, pady=10)
        logo_label = tk.Label(header_frame, text="HANDYPRO", font=("Arial", 20, "bold"), bg=self.COLOR_CONTENT_BG, fg=self.COLOR_FONT_PRIMARY)
        logo_label.pack(side=tk.LEFT)
        search_frame = tk.Frame(header_frame, bg=self.COLOR_CARD_BG, highlightthickness=1, highlightcolor=self.COLOR_BORDER)
        search_frame.pack(side=tk.RIGHT, padx=10)
        search_icon = tk.Label(search_frame, text="\U0001F50D", bg=self.COLOR_CARD_BG, font=self.FONT_NORMAL)
        search_icon.pack(side=tk.LEFT, padx=(10, 5))
        search_entry = tk.Entry(search_frame, font=self.FONT_NORMAL, relief=tk.FLAT, width=30, bg=self.COLOR_CARD_BG)
        search_entry.insert(0, "Search products")
        search_entry.pack(side=tk.LEFT, pady=8, padx=(0, 10))
        title_frame = tk.Frame(content_frame, bg=self.COLOR_CONTENT_BG)
        title_frame.grid(row=1, column=0, columnspan=3, sticky="w", padx=20, pady=(10, 5))
        overview_title = tk.Label(title_frame, text="Over View", font=self.FONT_BOLD_LARGE, bg=self.COLOR_CONTENT_BG, fg=self.COLOR_FONT_PRIMARY)
        overview_title.pack(side=tk.LEFT)
        refresh_btn = tk.Button(title_frame, text="\U0001F504 Refresh", font=self.FONT_SMALL_BOLD, relief=tk.FLAT, bg=self.COLOR_BLUE_DARK, fg="white", activebackground="#1565C0", activeforeground="white", command=self.load_data)
        refresh_btn.pack(side=tk.LEFT, padx=20)
        cards_frame = tk.Frame(content_frame, bg=self.COLOR_CONTENT_BG)
        cards_frame.grid(row=2, column=0, columnspan=3, sticky="ew", padx=15)
        self.total_products_label = self.create_overview_card(cards_frame, "\U0001F4E6", "...", "Total Products", self.COLOR_BLUE_LIGHT, self.COLOR_BLUE_DARK)
        self.total_stocks_label = self.create_overview_card(cards_frame, "\U0001F4E6", "...", "Total Stocks", self.COLOR_BLUE_LIGHT, self.COLOR_BLUE_DARK)
        self.running_low_label = self.create_overview_card(cards_frame, "\U000026A0", "...", "Running Low", self.COLOR_RED_LIGHT, self.COLOR_RED_DARK)
        self.out_of_stock_label = self.create_overview_card(cards_frame, "\U0000274C", "...", "Out of Stocks", self.COLOR_RED_LIGHT, self.COLOR_RED_DARK)
        self.create_report_calendar(content_frame)
        self.create_inventory_values_card(content_frame)
        self.create_inventory_health_card(content_frame)
        top_5_title = tk.Label(content_frame, text="Top 5 Most Selling Products", font=self.FONT_BOLD_LARGE, bg=self.COLOR_CONTENT_BG, fg=self.COLOR_FONT_PRIMARY)
        top_5_title.grid(row=4, column=0, columnspan=2, sticky="w", padx=20, pady=(20, 5))
        self.create_top_5_list_card(content_frame)
        
    def create_overview_card(self, parent, icon_text, number, text, icon_bg, icon_fg):
        # This method is unchanged
        card = tk.Frame(parent, bg=self.COLOR_CARD_BG, highlightthickness=1, highlightcolor=self.COLOR_BORDER)
        col_index = parent.grid_size()[0]
        card.grid(row=0, column=col_index, sticky="ew", padx=5, pady=5)
        parent.grid_columnconfigure(col_index, weight=1)
        icon_bg_frame = tk.Frame(card, bg=icon_bg, width=60, height=60)
        icon_bg_frame.pack(side=tk.LEFT, padx=15, pady=15)
        icon_bg_frame.pack_propagate(False)
        icon_label = tk.Label(icon_bg_frame, text=icon_text, font=self.FONT_ICON, bg=icon_bg, fg=icon_fg)
        icon_label.pack(expand=True)
        text_frame = tk.Frame(card, bg=self.COLOR_CARD_BG)
        text_frame.pack(side=tk.LEFT, padx=10, pady=15, anchor="w")
        number_label = tk.Label(text_frame, text=str(number), font=self.FONT_BOLD_LARGE, bg=self.COLOR_CARD_BG, fg=self.COLOR_FONT_PRIMARY)
        number_label.pack(anchor="w")
        text_label = tk.Label(text_frame, text=text, font=self.FONT_NORMAL, bg=self.COLOR_CARD_BG, fg=self.COLOR_FONT_SECONDARY)
        text_label.pack(anchor="w")
        return number_label

    def create_report_calendar(self, parent):
        """
        Creates the 'Report' card with a DYNAMIC calendar.
        This method is heavily modified to support 3 views.
        """
        frame = tk.Frame(parent, bg=self.COLOR_CARD_BG, highlightthickness=1, highlightcolor=self.COLOR_BORDER)
        frame.grid(row=3, column=0, sticky="nsew", padx=(20, 5), pady=10)
        
        # --- Header ---
        header_frame = tk.Frame(frame, bg=self.COLOR_CARD_BG)
        header_frame.pack(fill=tk.X, padx=15, pady=10)
        
        label = tk.Label(header_frame, text="Report", font=self.FONT_BOLD_MEDIUM, bg=self.COLOR_CARD_BG, fg=self.COLOR_FONT_PRIMARY)
        label.pack(side=tk.LEFT)
        
        # Frame for view toggle buttons
        btn_frame = tk.Frame(header_frame, bg=self.COLOR_CARD_BG)
        btn_frame.pack(side=tk.RIGHT)

        self.month_view_button = tk.Button(
            btn_frame, text="Month", font=self.FONT_SMALL_BOLD,
            relief=tk.FLAT, bg=self.COLOR_BLUE_DARK, fg="white", # Active by default
            command=lambda: self.set_calendar_view("month")
        )
        self.month_view_button.pack(side=tk.LEFT, padx=(0, 5))

        self.year_view_button = tk.Button(
            btn_frame, text="Year", font=self.FONT_SMALL_BOLD,
            relief=tk.FLAT, bg="#EEEEEE", # Inactive by default
            command=lambda: self.set_calendar_view("year")
        )
        self.year_view_button.pack(side=tk.LEFT, padx=(0, 5))
        
        self.decade_view_button = tk.Button(
            btn_frame, text="Decade", font=self.FONT_SMALL_BOLD,
            relief=tk.FLAT, bg="#EEEEEE", # Inactive by default
            command=lambda: self.set_calendar_view("decade")
        )
        self.decade_view_button.pack(side=tk.LEFT)

        # --- Calendar Navigation ---
        cal_nav_frame = tk.Frame(frame, bg=self.COLOR_CARD_BG)
        cal_nav_frame.pack(pady=5, fill=tk.X)
        
        prev_btn = tk.Button(cal_nav_frame, text="\u25C4", font=self.FONT_NORMAL, bg=self.COLOR_CARD_BG, relief=tk.FLAT, command=lambda: self.change_view_range(-1))
        prev_btn.pack(side=tk.LEFT, padx=20)
        
        # This label will be clicked to go "up" one view
        self.calendar_nav_label = tk.Label(cal_nav_frame, text="Month Year", font=self.FONT_BOLD_NORMAL, bg=self.COLOR_CARD_BG, cursor="hand2")
        self.calendar_nav_label.pack(side=tk.LEFT, expand=True)
        self.calendar_nav_label.bind("<Button-1>", self.go_to_higher_view)
        
        next_btn = tk.Button(cal_nav_frame, text="\u25BA", font=self.FONT_NORMAL, bg=self.COLOR_CARD_BG, relief=tk.FLAT, command=lambda: self.change_view_range(1))
        next_btn.pack(side=tk.RIGHT, padx=20)

        # --- Main Calendar Area (will hold three frames) ---
        self.calendar_main_frame = tk.Frame(frame, bg=self.COLOR_CARD_BG)
        self.calendar_main_frame.pack(pady=10, padx=15, expand=True, fill=tk.BOTH)

        self.calendar_days_frame = tk.Frame(self.calendar_main_frame, bg=self.COLOR_CARD_BG)
        self.calendar_months_frame = tk.Frame(self.calendar_main_frame, bg=self.COLOR_CARD_BG)
        self.calendar_years_frame = tk.Frame(self.calendar_main_frame, bg=self.COLOR_CARD_BG)
        
        # --- Selection Button ---
        self.select_all_button = tk.Button(
            frame, text="Select All", font=self.FONT_SMALL_BOLD, 
            relief=tk.FLAT, bg="#EEEEEE",
            command=self.toggle_select_all
        )
        self.select_all_button.pack(side=tk.BOTTOM, fill=tk.X, padx=15, pady=(0, 15))


    def draw_calendar(self):
        """(Re)draws the calendar based on the current view mode and date."""
        # Clear all frames and button references
        for frame in [self.calendar_days_frame, self.calendar_months_frame, self.calendar_years_frame]:
            for widget in frame.winfo_children():
                widget.destroy()
        
        for d in [self.date_buttons, self.month_buttons, self.year_buttons]:
            d.clear()

        # Update navigation label
        if self.calendar_view_mode == "month":
            self.calendar_nav_label.config(text=self.current_date.strftime("%B %Y"))
        elif self.calendar_view_mode == "year":
            self.calendar_nav_label.config(text=self.current_date.strftime("%Y"))
        else: # "decade"
            start_year = (self.current_date.year // 12) * 12
            end_year = start_year + 11
            self.calendar_nav_label.config(text=f"{start_year} - {end_year}")

        # Draw the correct view
        if self.calendar_view_mode == "month":
            self.draw_month_view()
        elif self.calendar_view_mode == "year":
            self.draw_year_view()
        else:
            self.draw_decade_view()
            
    def draw_month_view(self):
        """Draws the grid of days for the 'Month' view."""
        self.calendar_months_frame.pack_forget()
        self.calendar_years_frame.pack_forget()
        self.calendar_days_frame.pack(expand=True, fill=tk.BOTH)
        self.select_all_button.config(text="Select All (Month)")

        days = ["SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT"]
        for i, day in enumerate(days):
            tk.Label(
                self.calendar_days_frame, text=day, font=self.FONT_SMALL_BOLD, 
                bg=self.COLOR_CARD_BG, fg=self.COLOR_FONT_SECONDARY
            ).grid(row=0, column=i, padx=7, pady=5, sticky="nsew")

        cal = calendar.monthcalendar(self.current_date.year, self.current_date.month)
        
        for r, week in enumerate(cal):
            for c, day in enumerate(week):
                if day == 0:
                    tk.Label(self.calendar_days_frame, text="", bg=self.COLOR_CARD_BG).grid(row=r+1, column=c, padx=5, pady=3, sticky="nsew")
                else:
                    date_obj = datetime.date(self.current_date.year, self.current_date.month, day)
                    is_selected = date_obj in self.selected_dates
                    bg, fg = self.get_colors(is_selected)
                    
                    date_btn = tk.Button(
                        self.calendar_days_frame, text=str(day), font=self.FONT_SMALL,
                        bg=bg, fg=fg, relief=tk.FLAT,
                        command=lambda d=date_obj: self.on_date_click(d)
                    )
                    date_btn.grid(row=r+1, column=c, padx=3, pady=3, sticky="nsew")
                    self.date_buttons[date_obj] = date_btn
                    
        for i in range(7): self.calendar_days_frame.grid_columnconfigure(i, weight=1)
        for i in range(len(cal) + 1): self.calendar_days_frame.grid_rowconfigure(i, weight=1)

    def draw_year_view(self):
        """Draws the grid of months for the 'Year' view."""
        self.calendar_days_frame.pack_forget()
        self.calendar_years_frame.pack_forget()
        self.calendar_months_frame.pack(expand=True, fill=tk.BOTH)
        self.select_all_button.config(text="Select All (Year)")
        
        months = [datetime.date(2000, m, 1).strftime('%b') for m in range(1, 13)]
        
        for i, month_name in enumerate(months):
            row, col = i // 4, i % 4
            month_num = i + 1
            
            # Check if this entire month is selected
            is_selected = self.is_month_selected(self.current_date.year, month_num)
            bg, fg = self.get_colors(is_selected)
            
            month_btn = tk.Button(
                self.calendar_months_frame, text=month_name, font=self.FONT_BOLD_NORMAL,
                bg=bg, fg=fg, relief=tk.FLAT,
                command=lambda m=month_num: self.on_month_click(m)
            )
            month_btn.grid(row=row, column=col, padx=5, pady=5, sticky="nsew")
            self.month_buttons[month_num] = month_btn
            
        for i in range(4): self.calendar_months_frame.grid_columnconfigure(i, weight=1)
        for i in range(3): self.calendar_months_frame.grid_rowconfigure(i, weight=1)

    def draw_decade_view(self):
        """Draws the grid of years for the 'Decade' view."""
        self.calendar_days_frame.pack_forget()
        self.calendar_months_frame.pack_forget()
        self.calendar_years_frame.pack(expand=True, fill=tk.BOTH)
        self.select_all_button.config(text="Select All (Decade)")

        start_year = (self.current_date.year // 12) * 12 # 12-year block

        for i in range(12):
            row, col = i // 4, i % 3
            year = start_year + i
            
            is_selected = self.is_year_selected(year)
            bg, fg = self.get_colors(is_selected)

            year_btn = tk.Button(
                self.calendar_years_frame, text=str(year), font=self.FONT_BOLD_NORMAL,
                bg=bg, fg=fg, relief=tk.FLAT,
                command=lambda y=year: self.on_year_click(y)
            )
            year_btn.grid(row=row, column=col, padx=5, pady=5, sticky="nsew")
            self.year_buttons[year] = year_btn

        for i in range(3): self.calendar_years_frame.grid_columnconfigure(i, weight=1)
        for i in range(4): self.calendar_years_frame.grid_rowconfigure(i, weight=1)
        
    # --- Click Handlers ---

    def on_date_click(self, date_obj):
        """Handles toggling a date's selection state."""
        dates = {date_obj}
        add = date_obj not in self.selected_dates
        self.add_or_remove_dates(dates, add)
        
        # Update button visual
        bg, fg = self.get_colors(add)
        self.date_buttons[date_obj].config(bg=bg, fg=fg)

    def on_month_click(self, month_num):
        """Toggles all dates in a selected month."""
        year = self.current_date.year
        dates = self.get_dates_in_month(year, month_num)
        
        # Add if not all dates are already a subset of selected_dates
        add = not dates.issubset(self.selected_dates)
        self.add_or_remove_dates(dates, add)

        # Update button visual
        bg, fg = self.get_colors(add)
        self.month_buttons[month_num].config(bg=bg, fg=fg)

    def on_year_click(self, year):
        """Toggles all dates in a selected year."""
        dates = self.get_dates_in_year(year)
        
        # Add if not all dates are already a subset of selected_dates
        add = not dates.issubset(self.selected_dates)
        self.add_or_remove_dates(dates, add)

        # Update button visual
        bg, fg = self.get_colors(add)
        self.year_buttons[year].config(bg=bg, fg=fg)

    # --- Navigation and View Handlers ---
    
    def change_view_range(self, delta):
        """Handles the < and > navigation buttons."""
        if self.calendar_view_mode == "month":
            new_month, new_year = self.current_date.month + delta, self.current_date.year
            if new_month > 12: new_month, new_year = 1, new_year + 1
            elif new_month < 1: new_month, new_year = 12, new_year - 1
            self.current_date = self.current_date.replace(year=new_year, month=new_month, day=1)
        
        elif self.calendar_view_mode == "year":
            self.current_date = self.current_date.replace(year=self.current_date.year + delta)
            
        else: # "decade"
            self.current_date = self.current_date.replace(year=self.current_date.year + (delta * 12))
            
        self.draw_calendar()

    def set_calendar_view(self, mode):
        """Switches the calendar between 'month', 'year', and 'decade' view."""
        self.calendar_view_mode = mode
        
        # Update button highlights
        self.month_view_button.config(bg=self.get_colors(mode == "month")[0], fg=self.get_colors(mode == "month")[1])
        self.year_view_button.config(bg=self.get_colors(mode == "year")[0], fg=self.get_colors(mode == "year")[1])
        self.decade_view_button.config(bg=self.get_colors(mode == "decade")[0], fg=self.get_colors(mode == "decade")[1])
        
        self.draw_calendar()
        
    def go_to_higher_view(self, event):
        """Handles clicking the nav label to go up a view."""
        if self.calendar_view_mode == "month":
            self.set_calendar_view("year")
        elif self.calendar_view_mode == "year":
            self.set_calendar_view("decade")

    # --- Selection Handlers ---

    def toggle_select_all(self):
        """Selects or deselects all items in the current view."""
        if self.calendar_view_mode == "month":
            year, month = self.current_date.year, self.current_date.month
            dates = self.get_dates_in_month(year, month)
            add = not dates.issubset(self.selected_dates)
            
        elif self.calendar_view_mode == "year":
            year = self.current_date.year
            dates = self.get_dates_in_year(year)
            add = not dates.issubset(self.selected_dates)
            
        else: # "decade"
            start_year = (self.current_date.year // 12) * 12
            dates = set()
            all_selected = True
            for i in range(12):
                year_dates = self.get_dates_in_year(start_year + i)
                dates.update(year_dates)
                if not year_dates.issubset(self.selected_dates):
                    all_selected = False
            add = not all_selected

        self.add_or_remove_dates(dates, add=add)
        self.draw_calendar()
        # print(f"Total selected dates: {len(self.selected_dates)}") # For debugging

    # --- Helper Functions ---
    
    def get_colors(self, is_selected):
        """Returns the (bg, fg) colors for a button state."""
        if is_selected:
            return (self.COLOR_BLUE_DARK, "white")
        else:
            return ("#EEEEEE", self.COLOR_FONT_PRIMARY) # Inactive/default
            
    def add_or_remove_dates(self, dates_set, add=True):
        """Efficiently adds or removes a set of dates."""
        if add:
            self.selected_dates.update(dates_set)
        else:
            self.selected_dates.difference_update(dates_set)
            
    def get_dates_in_month(self, year, month):
        """Returns a set of all date objects in a given month."""
        dates = set()
        num_days = calendar.monthrange(year, month)[1]
        for day in range(1, num_days + 1):
            dates.add(datetime.date(year, month, day))
        return dates

    def get_dates_in_year(self, year):
        """Returns a set of all date objects in a given year."""
        dates = set()
        for month in range(1, 13):
            dates.update(self.get_dates_in_month(year, month))
        return dates
        
    def is_month_selected(self, year, month):
        """Checks if all dates in a month are in selected_dates."""
        return self.get_dates_in_month(year, month).issubset(self.selected_dates)

    def is_year_selected(self, year):
        """Checks if all dates in a year are in selected_dates."""
        return self.get_dates_in_year(year).issubset(self.selected_dates)


    # --- UNCHANGED METHODS BELOW ---
    
    def create_inventory_values_card(self, parent):
        # This method is unchanged
        frame = tk.Frame(parent, bg=self.COLOR_CARD_BG, highlightthickness=1, highlightcolor=self.COLOR_BORDER)
        frame.grid(row=3, column=1, sticky="nsew", padx=5, pady=10)
        frame.grid_propagate(False)
        label = tk.Label(frame, text="Inventory Values", font=self.FONT_BOLD_MEDIUM, bg=self.COLOR_CARD_BG, fg=self.COLOR_FONT_PRIMARY)
        label.pack(anchor="w", padx=15, pady=10)
        pie_frame = tk.Frame(frame, bg=self.COLOR_CARD_BG)
        pie_frame.pack(pady=10, padx=20, expand=True)
        self.pie_canvas = tk.Canvas(pie_frame, width=180, height=180, bg=self.COLOR_CARD_BG, highlightthickness=0)
        self.pie_canvas.pack(side=tk.LEFT, padx=10)
        legend_frame = tk.Frame(pie_frame, bg=self.COLOR_CARD_BG)
        legend_frame.pack(side=tk.LEFT, padx=10, anchor="w")
        tk.Label(legend_frame, text="Remaining Units", font=self.FONT_SMALL, bg=self.COLOR_CARD_BG).pack(anchor="w")
        self.remaining_units_label = tk.Label(legend_frame, text="...", font=self.FONT_SMALL_BOLD, bg=self.COLOR_CARD_BG)
        self.remaining_units_label.pack(anchor="w")
        self.remaining_pct_label = tk.Label(legend_frame, text="...", font=self.FONT_SMALL_BOLD, bg=self.COLOR_CARD_BG, fg=self.COLOR_SIDEBAR_ACCENT)
        self.remaining_pct_label.pack(anchor="w", pady=(0, 10))
        tk.Label(legend_frame, text="Sold Units", font=self.FONT_SMALL, bg=self.COLOR_CARD_BG).pack(anchor="w")
        self.sold_units_label = tk.Label(legend_frame, text="...", font=self.FONT_SMALL_BOLD, bg=self.COLOR_CARD_BG)
        self.sold_units_label.pack(anchor="w")
        self.sold_pct_label = tk.Label(legend_frame, text="...", font=self.FONT_SMALL_BOLD, bg=self.COLOR_CARD_BG, fg=self.COLOR_SIDEBAR_BG)
        self.sold_pct_label.pack(anchor="w", pady=(0, 10))
        tk.Label(legend_frame, text="Total units:", font=self.FONT_SMALL_BOLD, bg=self.COLOR_CARD_BG, fg=self.COLOR_BLUE_DARK).pack(anchor="w", pady=(10,0))
        self.total_units_label = tk.Label(legend_frame, text="...", font=self.FONT_SMALL_BOLD, bg=self.COLOR_CARD_BG, fg=self.COLOR_BLUE_DARK)
        self.total_units_label.pack(anchor="w")

    def create_inventory_health_card(self, parent):
        # This method is unchanged
        frame = tk.Frame(parent, bg=self.COLOR_CARD_BG, highlightthickness=1, highlightcolor=self.COLOR_BORDER)
        frame.grid(row=3, column=2, rowspan=3, sticky="nsew", padx=(5, 20), pady=10)
        label = tk.Label(frame, text="Inventory Health", font=self.FONT_BOLD_MEDIUM, bg=self.COLOR_CARD_BG, fg=self.COLOR_FONT_PRIMARY)
        label.pack(anchor="w", padx=15, pady=10)
        self.health_list_frame = tk.Frame(frame, bg=self.COLOR_CARD_BG)
        self.health_list_frame.pack(fill=tk.X, padx=15, pady=5)
        
    def create_health_bar(self, parent, item_name, color, percentage):
        # This method is unchanged
        item_frame = tk.Frame(parent, bg=self.COLOR_CARD_BG)
        item_frame.pack(fill=tk.X, pady=3)
        item_label = tk.Label(item_frame, text=item_name, font=self.FONT_SMALL, bg=self.COLOR_CARD_BG, width=16, anchor="w")
        item_label.pack(side=tk.LEFT)
        bar_container = tk.Frame(item_frame, bg="#E0E0E0", height=10)
        bar_container.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        bar = tk.Frame(bar_container, bg=color, height=10)
        bar.place(relwidth=(percentage / 100), relheight=1.0)
        
    def create_top_5_list_card(self, parent):
        # This method is unchanged
        frame = tk.Frame(parent, bg=self.COLOR_CARD_BG, highlightthickness=1, highlightcolor=self.COLOR_BORDER)
        frame.grid(row=5, column=0, columnspan=2, sticky="new", padx=(20, 5), pady=10)
        self.top1_label = tk.Label(frame, text="1. ...", font=self.FONT_NORMAL, bg=self.COLOR_CARD_BG)
        self.top1_label.grid(row=0, column=0, sticky="w", padx=20, pady=10)
        self.top2_label = tk.Label(frame, text="2. ...", font=self.FONT_NORMAL, bg=self.COLOR_CARD_BG)
        self.top2_label.grid(row=0, column=1, sticky="w", padx=20, pady=10)
        self.top3_label = tk.Label(frame, text="3. ...", font=self.FONT_NORMAL, bg=self.COLOR_CARD_BG)
        self.top3_label.grid(row=0, column=2, sticky="w", padx=20, pady=10)
        self.top4_label = tk.Label(frame, text="4. ...", font=self.FONT_NORMAL, bg=self.COLOR_CARD_BG)
        self.top4_label.grid(row=1, column=0, sticky="w", padx=20, pady=10)
        self.top5_label = tk.Label(frame, text="5. ...", font=self.FONT_NORMAL, bg=self.COLOR_CARD_BG)
        self.top5_label.grid(row=1, column=1, sticky="w", padx=20, pady=10)
        frame.grid_columnconfigure(0, weight=1)
        frame.grid_columnconfigure(1, weight=1)
        frame.grid_columnconfigure(2, weight=1)

    def load_data(self):
        # This method is unchanged
        print("UI: Loading all data...")
        overview_data = db_handler.get_overview_data()
        self.total_products_label.config(text=overview_data["total_products"])
        self.total_stocks_label.config(text=overview_data["total_stocks"])
        self.running_low_label.config(text=overview_data["running_low"])
        self.out_of_stock_label.config(text=overview_data["out_of_stock"])
        inv_values = db_handler.get_inventory_values()
        sold, remaining = inv_values["sold"], inv_values["remaining"]
        total = sold + remaining
        sold_pct = (sold / total) if total > 0 else 0
        remaining_pct = (remaining / total) if total > 0 else 0
        self.remaining_units_label.config(text=f"{remaining}")
        self.remaining_pct_label.config(text=f"{remaining_pct:.0%}")
        self.sold_units_label.config(text=f"{sold}")
        self.sold_pct_label.config(text=f"{sold_pct:.0%}")
        self.total_units_label.config(text=f"{total}")
        self.pie_canvas.delete("all")
        sold_angle = 360 * sold_pct
        remaining_angle = 360 * remaining_pct
        if sold > 0: self.pie_canvas.create_arc(5, 5, 175, 175, start=90, extent=sold_angle, fill=self.COLOR_SIDEBAR_BG, outline=self.COLOR_SIDEBAR_BG)
        if remaining > 0: self.pie_canvas.create_arc(5, 5, 175, 175, start=90+sold_angle, extent=remaining_angle, fill="#B2DFDB", outline="#B2DFDB")
        if total == 0: self.pie_canvas.create_arc(5, 5, 175, 175, start=90, extent=360, fill="#E0E0E0", outline="#E0E0E0")
        for widget in self.health_list_frame.winfo_children(): widget.destroy()
        health_data = db_handler.get_inventory_health()
        for name, percent in health_data:
            color = self.COLOR_BAR_GREEN_DARK
            if percent < 20: color = self.COLOR_BAR_RED
            elif percent < 40: color = self.COLOR_BAR_ORANGE
            elif percent < 70: color = self.COLOR_BAR_YELLOW
            elif percent < 90: color = self.COLOR_BAR_GREEN_LIGHT
            self.create_health_bar(self.health_list_frame, name, color, percent)
        top_5_data = db_handler.get_top_selling_products()
        self.top1_label.config(text=top_5_data[0])
        self.top2_label.config(text=top_5_data[1])
        self.top3_label.config(text=top_5_data[2])
        self.top4_label.config(text=top_5_data[3])
        self.top5_label.config(text=top_5_data[4])
        print("UI: All data loaded and displayed.")

if __name__ == "__main__":
    root = tk.Tk()
    app = DashboardApp(root)
    root.mainloop()