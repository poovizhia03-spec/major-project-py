"""
app.py
------
MediStore Pharmacy Management System - Tkinter GUI (Dark / Neon-Green Theme)
Backend: MySQL (via data_manager.py / mysql.connector)

Run:
    1. Import database.sql into MySQL first.
    2. pip install mysql-connector-python
    3. python app.py

Default login -> username: admin | password: admin123
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

from data_manager import DataManager

dm = DataManager()

# ----------------------------------------------------------------------
# THEME - dark background with neon-green accents (MediStore style)
# ----------------------------------------------------------------------
APP_BG = "#121212"          # main background
CARD_BG = "#1c1c1c"         # panels / cards / tables
SIDEBAR_BG = "#0a0a0a"      # sidebar / darkest panel
BORDER_COLOR = "#333333"

ACCENT = "#39ff14"          # neon green (headings, brand, highlights)
ACCENT_DARK = "#2ecc71"     # slightly softer green for buttons
TEXT_LIGHT = "#ffffff"
TEXT_MUTED = "#9aa0a6"
ALERT_RED = "#ff5c5c"

BTN_ADD_BG = "#7fffd4"      # mint - Add
BTN_EDIT_BG = "#ffffff"     # white - Edit
BTN_RESTOCK_BG = "#39ff14"  # green - Restock / positive actions
BTN_DELETE_BG = "#ff6b6b"   # red - Delete / logout
BTN_TEXT_DARK = "#000000"

FONT_NORMAL = ("Segoe UI", 10)
FONT_HEADING = ("Segoe UI", 18, "bold")
FONT_SUB = ("Segoe UI", 12, "bold")
FONT_BRAND = ("Segoe UI", 18, "bold")


def style_dark_treeview(style: ttk.Style):
    """Configure ttk Treeview / Combobox / Scrollbar to match the dark theme."""
    style.theme_use("clam")

    style.configure("Treeview",
                     background=CARD_BG,
                     fieldbackground=CARD_BG,
                     foreground=TEXT_LIGHT,
                     rowheight=28,
                     borderwidth=0,
                     font=FONT_NORMAL)
    style.map("Treeview",
              background=[("selected", ACCENT)],
              foreground=[("selected", "#000000")])

    style.configure("Treeview.Heading",
                     background="#101010",
                     foreground=ACCENT,
                     font=("Segoe UI", 10, "bold"),
                     borderwidth=0,
                     relief="flat")
    style.map("Treeview.Heading", background=[("active", "#101010")])

    style.configure("Vertical.TScrollbar", background=SIDEBAR_BG, troughcolor=APP_BG,
                     bordercolor=APP_BG, arrowcolor=ACCENT)

    style.configure("TCombobox",
                     fieldbackground=CARD_BG,
                     background=CARD_BG,
                     foreground=TEXT_LIGHT,
                     arrowcolor=ACCENT)
    style.map("TCombobox", fieldbackground=[("readonly", CARD_BG)],
              foreground=[("readonly", TEXT_LIGHT)])

    style.configure("Dark.TCheckbutton",
                     background=APP_BG, foreground=TEXT_LIGHT, font=FONT_NORMAL)
    style.map("Dark.TCheckbutton", background=[("active", APP_BG)])


def make_button(parent, text, bg, command, fg=BTN_TEXT_DARK, padx=15, pady=6):
    return tk.Button(parent, text=text, font=("Segoe UI", 10, "bold"), bg=bg, fg=fg,
                      activebackground=bg, activeforeground=fg, relief="flat",
                      bd=0, padx=padx, pady=pady, cursor="hand2", command=command)


# ======================================================================
# LOGIN WINDOW
# ======================================================================
class LoginWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("MediStore - Login")
        self.geometry("420x400")
        self.resizable(False, False)
        self.configure(bg=APP_BG)
        self._build_ui()

    def _build_ui(self):
        card = tk.Frame(self, bg=CARD_BG, bd=0, highlightbackground=BORDER_COLOR,
                         highlightthickness=1)
        card.place(relx=0.5, rely=0.5, anchor="center", width=340, height=330)

        tk.Label(card, text="\U0001F48A MediStore", font=FONT_BRAND,
                  bg=CARD_BG, fg=ACCENT).pack(pady=(25, 5))
        tk.Label(card, text="Pharmacy Management System", font=("Segoe UI", 9),
                  bg=CARD_BG, fg=TEXT_MUTED).pack(pady=(0, 20))

        tk.Label(card, text="Username", font=FONT_NORMAL, bg=CARD_BG, fg=TEXT_LIGHT,
                  anchor="w").pack(fill="x", padx=40)
        self.username_entry = tk.Entry(card, font=FONT_NORMAL, bg="#0f0f0f", fg=TEXT_LIGHT,
                                        insertbackground=TEXT_LIGHT, relief="flat")
        self.username_entry.pack(fill="x", padx=40, pady=(0, 12), ipady=4)
        self.username_entry.insert(0, "admin")

        tk.Label(card, text="Password", font=FONT_NORMAL, bg=CARD_BG, fg=TEXT_LIGHT,
                  anchor="w").pack(fill="x", padx=40)
        self.password_entry = tk.Entry(card, font=FONT_NORMAL, show="*", bg="#0f0f0f",
                                        fg=TEXT_LIGHT, insertbackground=TEXT_LIGHT, relief="flat")
        self.password_entry.pack(fill="x", padx=40, pady=(0, 20), ipady=4)
        self.password_entry.bind("<Return>", lambda e: self.login())

        make_button(card, "Login", ACCENT, self.login, padx=0, pady=8).pack(
            fill="x", padx=40)

    def login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()

        if not username or not password:
            messagebox.showwarning("Login", "Please enter both username and password.")
            return

        try:
            user = dm.verify_login(username, password)
        except ConnectionError as e:
            messagebox.showerror("Database Error", str(e))
            return

        if user:
            self.destroy()
            main_app = MainApplication(user)
            main_app.mainloop()
        else:
            messagebox.showerror("Login Failed", "Invalid username or password.")


# ======================================================================
# MAIN APPLICATION (Dashboard + all modules)
# ======================================================================
class MainApplication(tk.Tk):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.title("MediStore Pharmacy Management System")
        self.geometry("1200x700")
        self.minsize(1050, 620)
        self.configure(bg=APP_BG)

        self.style = ttk.Style(self)
        style_dark_treeview(self.style)

        self.cart_items = []  # for billing

        self._build_sidebar()
        self._build_content_area()
        self.show_dashboard()

    # ------------------------------------------------------------
    # Sidebar / navigation
    # ------------------------------------------------------------
    def _build_sidebar(self):
        sidebar = tk.Frame(self, bg=SIDEBAR_BG, width=220)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        tk.Label(sidebar, text="\U0001F48A MediStore", font=("Segoe UI", 16, "bold"),
                  bg=SIDEBAR_BG, fg=ACCENT).pack(pady=(25, 0))
        tk.Label(sidebar, text="Pharmacy System", font=("Segoe UI", 9),
                  bg=SIDEBAR_BG, fg=TEXT_MUTED).pack(pady=(0, 25))

        buttons = [
            ("Dashboard", self.show_dashboard),
            ("Medicine Management", self.show_medicines),
            ("Billing System", self.show_billing),
            ("Stock Management", self.show_stock),
            ("Sales History", self.show_sales_history),
            ("Reports", self.show_reports),
            ("Low Stock Alert", self.show_low_stock),
            ("Expiry Alert", self.show_expiry_alert),
        ]
        for text, cmd in buttons:
            b = tk.Button(sidebar, text=text, font=FONT_NORMAL, bg=SIDEBAR_BG, fg=TEXT_LIGHT,
                           bd=0, anchor="w", padx=20, pady=10, cursor="hand2",
                           activebackground="#1a1a1a", activeforeground=ACCENT,
                           command=cmd)
            b.pack(fill="x")

        tk.Frame(sidebar, bg=SIDEBAR_BG).pack(expand=True, fill="both")

        tk.Label(sidebar, text=f"Logged in as:\n{self.user.get('username', '')}",
                  font=("Segoe UI", 9), bg=SIDEBAR_BG, fg=TEXT_MUTED, justify="left").pack(
            anchor="w", padx=20, pady=(0, 5))
        make_button(sidebar, "Logout", BTN_DELETE_BG, self.logout, pady=8).pack(
            fill="x", padx=15, pady=(0, 20))

    def _build_content_area(self):
        self.content = tk.Frame(self, bg=APP_BG)
        self.content.pack(side="right", fill="both", expand=True)

    def clear_content(self):
        for widget in self.content.winfo_children():
            widget.destroy()

    def logout(self):
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            self.destroy()
            login = LoginWindow()
            login.mainloop()

    # ==============================================================
    # DASHBOARD
    # ==============================================================
    def show_dashboard(self):
        self.clear_content()
        tk.Label(self.content, text="Dashboard", font=FONT_HEADING, bg=APP_BG, fg=ACCENT).pack(
            anchor="w", padx=30, pady=(25, 15))

        try:
            stats = dm.get_dashboard_stats()
        except ConnectionError as e:
            messagebox.showerror("Database Error", str(e))
            return

        cards_frame = tk.Frame(self.content, bg=APP_BG)
        cards_frame.pack(fill="x", padx=30)

        cards = [
            ("Total Medicines", stats["total_medicines"], ACCENT_DARK),
            ("Low Stock Items", stats["low_stock_count"], "#e67e22"),
            ("Expiring Soon", stats["expiring_count"], ALERT_RED),
            ("Total Invoices", stats["total_invoices"], "#3498db"),
        ]
        for i, (label, value, color) in enumerate(cards):
            card = tk.Frame(cards_frame, bg=CARD_BG, width=250, height=100,
                             highlightbackground=color, highlightthickness=2)
            card.grid(row=0, column=i, padx=10, pady=10, sticky="nsew")
            card.grid_propagate(False)
            cards_frame.columnconfigure(i, weight=1)
            tk.Label(card, text=str(value), font=("Segoe UI", 22, "bold"),
                      bg=CARD_BG, fg=color).pack(pady=(15, 0))
            tk.Label(card, text=label, font=FONT_NORMAL, bg=CARD_BG, fg=TEXT_LIGHT).pack()

        revenue_frame = tk.Frame(self.content, bg=CARD_BG, highlightbackground=BORDER_COLOR,
                                   highlightthickness=1)
        revenue_frame.pack(fill="x", padx=30, pady=20)
        tk.Label(revenue_frame, text="Revenue Summary", font=FONT_SUB, bg=CARD_BG, fg=ACCENT).pack(
            anchor="w", padx=20, pady=(15, 5))
        tk.Label(revenue_frame,
                  text=f"Total Revenue: Rs.{float(stats['total_revenue']):.2f}    |    "
                       f"Today's Revenue: Rs.{float(stats['today_revenue']):.2f}    |    "
                       f"Today's Invoices: {stats['today_invoices']}",
                  font=FONT_NORMAL, bg=CARD_BG, fg=TEXT_LIGHT).pack(anchor="w", padx=20, pady=(0, 15))

    # ==============================================================
    # MEDICINE MANAGEMENT
    # ==============================================================
    def show_medicines(self):
        self.clear_content()
        tk.Label(self.content, text="Inventory Management", font=FONT_HEADING, bg=APP_BG,
                  fg=ACCENT).pack(anchor="w", padx=30, pady=(25, 10))

        form_frame = tk.LabelFrame(self.content, text="Medicine Details", font=FONT_NORMAL,
                                     bg=CARD_BG, fg=ACCENT, padx=15, pady=15,
                                     highlightbackground=BORDER_COLOR)
        form_frame.pack(fill="x", padx=30)

        labels = ["Name", "Category", "Manufacturer", "Batch No",
                  "Quantity", "Unit Price", "Reorder Level", "Expiry Date (YYYY-MM-DD)"]
        self.med_entries = {}
        for i, label in enumerate(labels):
            row, col = divmod(i, 4)
            tk.Label(form_frame, text=label, font=FONT_NORMAL, bg=CARD_BG, fg=TEXT_LIGHT).grid(
                row=row * 2, column=col, sticky="w", padx=8, pady=(5, 0))
            entry = tk.Entry(form_frame, font=FONT_NORMAL, width=20, bg="#0f0f0f", fg=TEXT_LIGHT,
                              insertbackground=TEXT_LIGHT, relief="flat")
            entry.grid(row=row * 2 + 1, column=col, padx=8, pady=(0, 8), ipady=3)
            self.med_entries[label] = entry

        self.selected_medicine_id = None

        btn_frame = tk.Frame(form_frame, bg=CARD_BG)
        btn_frame.grid(row=4, column=0, columnspan=4, pady=10, sticky="w")
        make_button(btn_frame, "+ Add Medicine", BTN_ADD_BG, self.add_medicine).pack(
            side="left", padx=5)
        make_button(btn_frame, "Edit", BTN_EDIT_BG, self.update_medicine).pack(
            side="left", padx=5)
        make_button(btn_frame, "Restock", BTN_RESTOCK_BG, self.restock_selected_medicine).pack(
            side="left", padx=5)
        make_button(btn_frame, "Delete", BTN_DELETE_BG, self.delete_medicine, fg="#ffffff").pack(
            side="left", padx=5)
        make_button(btn_frame, "Clear Form", "#3a3a3a", self.clear_medicine_form,
                     fg=TEXT_LIGHT).pack(side="left", padx=5)

        search_frame = tk.Frame(self.content, bg=APP_BG)
        search_frame.pack(fill="x", padx=30, pady=(15, 5))
        tk.Label(search_frame, text="Search:", font=FONT_NORMAL, bg=APP_BG, fg=TEXT_LIGHT).pack(
            side="left")
        self.med_search_entry = tk.Entry(search_frame, font=FONT_NORMAL, width=30, bg="#0f0f0f",
                                          fg=TEXT_LIGHT, insertbackground=TEXT_LIGHT, relief="flat")
        self.med_search_entry.pack(side="left", padx=8, ipady=3)
        self.med_search_entry.bind("<KeyRelease>", lambda e: self.load_medicines())

        self.alerts_only_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(search_frame, text="Alerts only", variable=self.alerts_only_var,
                         style="Dark.TCheckbutton",
                         command=self.load_medicines).pack(side="left", padx=(20, 8))

        make_button(search_frame, "Refresh", "#3a3a3a", self.load_medicines,
                     fg=TEXT_LIGHT).pack(side="left", padx=8)

        table_frame = tk.Frame(self.content, bg=APP_BG)
        table_frame.pack(fill="both", expand=True, padx=30, pady=(5, 20))

        cols = ("id", "name", "category", "manufacturer", "batch_no",
                "quantity", "unit_price", "reorder_level", "expiry_date")
        self.med_tree = ttk.Treeview(table_frame, columns=cols, show="headings", height=12)
        for c in cols:
            self.med_tree.heading(c, text=c.replace("_", " ").title())
            self.med_tree.column(c, width=110, anchor="center")
        self.med_tree.tag_configure("alert", foreground=ALERT_RED)
        self.med_tree.tag_configure("normal", foreground=TEXT_LIGHT)
        self.med_tree.pack(fill="both", expand=True, side="left")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.med_tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.med_tree.configure(yscrollcommand=scrollbar.set)
        self.med_tree.bind("<<TreeviewSelect>>", self.on_medicine_select)

        self.load_medicines()

    def clear_medicine_form(self):
        for entry in self.med_entries.values():
            entry.delete(0, tk.END)
        self.selected_medicine_id = None

    def get_medicine_form_values(self):
        try:
            name = self.med_entries["Name"].get().strip()
            category = self.med_entries["Category"].get().strip()
            manufacturer = self.med_entries["Manufacturer"].get().strip()
            batch_no = self.med_entries["Batch No"].get().strip()
            quantity = int(self.med_entries["Quantity"].get().strip() or 0)
            unit_price = float(self.med_entries["Unit Price"].get().strip() or 0)
            reorder_level = int(self.med_entries["Reorder Level"].get().strip() or 10)
            expiry_date = self.med_entries["Expiry Date (YYYY-MM-DD)"].get().strip() or None

            if not name:
                messagebox.showwarning("Validation", "Medicine name is required.")
                return None
            return (name, category, manufacturer, batch_no, quantity,
                    unit_price, reorder_level, expiry_date)
        except ValueError:
            messagebox.showerror("Validation", "Quantity, Unit Price and Reorder Level must be numbers.")
            return None

    def add_medicine(self):
        values = self.get_medicine_form_values()
        if values is None:
            return
        try:
            dm.add_medicine(*values)
            messagebox.showinfo("Success", "Medicine added successfully.")
            self.clear_medicine_form()
            self.load_medicines()
        except ConnectionError as e:
            messagebox.showerror("Database Error", str(e))

    def update_medicine(self):
        if not self.selected_medicine_id:
            messagebox.showwarning("Edit", "Please select a medicine from the table first.")
            return
        values = self.get_medicine_form_values()
        if values is None:
            return
        try:
            dm.update_medicine(self.selected_medicine_id, *values)
            messagebox.showinfo("Success", "Medicine updated successfully.")
            self.clear_medicine_form()
            self.load_medicines()
        except ConnectionError as e:
            messagebox.showerror("Database Error", str(e))

    def restock_selected_medicine(self):
        if not self.selected_medicine_id:
            messagebox.showwarning("Restock", "Please select a medicine from the table first.")
            return

        win = tk.Toplevel(self)
        win.title("Restock Medicine")
        win.geometry("300x150")
        win.configure(bg=CARD_BG)
        tk.Label(win, text="Quantity to add:", font=FONT_NORMAL, bg=CARD_BG, fg=TEXT_LIGHT).pack(
            pady=(20, 5))
        qty_entry = tk.Entry(win, font=FONT_NORMAL, bg="#0f0f0f", fg=TEXT_LIGHT,
                              insertbackground=TEXT_LIGHT, relief="flat")
        qty_entry.pack(pady=5, ipady=3, padx=30, fill="x")
        qty_entry.focus_set()

        def confirm_restock():
            try:
                qty = int(qty_entry.get().strip())
                if qty <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Restock", "Enter a valid positive quantity.")
                return
            try:
                dm.adjust_stock(self.selected_medicine_id, qty)
                messagebox.showinfo("Restock", "Stock restocked successfully.")
                win.destroy()
                self.clear_medicine_form()
                self.load_medicines()
            except ConnectionError as e:
                messagebox.showerror("Database Error", str(e))

        make_button(win, "Confirm Restock", BTN_RESTOCK_BG, confirm_restock).pack(pady=15)

    def delete_medicine(self):
        if not self.selected_medicine_id:
            messagebox.showwarning("Delete", "Please select a medicine from the table first.")
            return
        if not messagebox.askyesno("Confirm Delete", "Delete the selected medicine?"):
            return
        try:
            dm.delete_medicine(self.selected_medicine_id)
            messagebox.showinfo("Success", "Medicine deleted successfully.")
            self.clear_medicine_form()
            self.load_medicines()
        except ConnectionError as e:
            messagebox.showerror("Database Error", str(e))

    def on_medicine_select(self, event):
        selection = self.med_tree.selection()
        if not selection:
            return
        values = self.med_tree.item(selection[0], "values")
        self.selected_medicine_id = int(values[0])
        keys = ["Name", "Category", "Manufacturer", "Batch No",
                "Quantity", "Unit Price", "Reorder Level", "Expiry Date (YYYY-MM-DD)"]
        for key, val in zip(keys, values[1:]):
            self.med_entries[key].delete(0, tk.END)
            self.med_entries[key].insert(0, val if val is not None else "")

    def load_medicines(self):
        for row in self.med_tree.get_children():
            self.med_tree.delete(row)
        keyword = self.med_search_entry.get().strip() if hasattr(self, "med_search_entry") else ""
        try:
            meds = dm.search_medicines(keyword) if keyword else dm.get_all_medicines()
        except ConnectionError as e:
            messagebox.showerror("Database Error", str(e))
            return

        alerts_only = self.alerts_only_var.get() if hasattr(self, "alerts_only_var") else False

        for m in meds:
            is_low_stock = m["quantity"] <= m["reorder_level"]
            is_expiring = False
            if m["expiry_date"]:
                try:
                    exp = m["expiry_date"]
                    if hasattr(exp, "toordinal"):
                        days_left = (exp - datetime.now().date()).days
                    else:
                        days_left = (datetime.strptime(str(exp), "%Y-%m-%d").date() -
                                     datetime.now().date()).days
                    is_expiring = days_left <= 90
                except (ValueError, TypeError):
                    is_expiring = False

            is_alert = is_low_stock or is_expiring
            if alerts_only and not is_alert:
                continue

            tag = "alert" if is_alert else "normal"
            self.med_tree.insert("", "end", values=(
                m["id"], m["name"], m["category"], m["manufacturer"], m["batch_no"],
                m["quantity"], f'{float(m["unit_price"]):.2f}', m["reorder_level"],
                m["expiry_date"]
            ), tags=(tag,))

    # ==============================================================
    # BILLING SYSTEM
    # ==============================================================
    def show_billing(self):
        self.clear_content()
        self.cart_items = []
        tk.Label(self.content, text="Billing System", font=FONT_HEADING, bg=APP_BG,
                  fg=ACCENT).pack(anchor="w", padx=30, pady=(25, 10))

        top_frame = tk.Frame(self.content, bg=APP_BG)
        top_frame.pack(fill="x", padx=30)

        tk.Label(top_frame, text="Customer Name:", font=FONT_NORMAL, bg=APP_BG, fg=TEXT_LIGHT).grid(
            row=0, column=0, sticky="w", padx=5)
        self.customer_name_entry = tk.Entry(top_frame, font=FONT_NORMAL, width=20, bg="#0f0f0f",
                                             fg=TEXT_LIGHT, insertbackground=TEXT_LIGHT, relief="flat")
        self.customer_name_entry.grid(row=0, column=1, padx=5, ipady=3)

        tk.Label(top_frame, text="Phone:", font=FONT_NORMAL, bg=APP_BG, fg=TEXT_LIGHT).grid(
            row=0, column=2, sticky="w", padx=5)
        self.customer_phone_entry = tk.Entry(top_frame, font=FONT_NORMAL, width=15, bg="#0f0f0f",
                                              fg=TEXT_LIGHT, insertbackground=TEXT_LIGHT, relief="flat")
        self.customer_phone_entry.grid(row=0, column=3, padx=5, ipady=3)

        select_frame = tk.LabelFrame(self.content, text="Add Item", font=FONT_NORMAL,
                                       bg=CARD_BG, fg=ACCENT, padx=15, pady=10)
        select_frame.pack(fill="x", padx=30, pady=15)

        tk.Label(select_frame, text="Medicine:", font=FONT_NORMAL, bg=CARD_BG, fg=TEXT_LIGHT).grid(
            row=0, column=0, sticky="w")
        self.billing_medicines = dm.get_all_medicines()
        med_names = [f'{m["id"]} - {m["name"]} (Stock: {m["quantity"]})' for m in self.billing_medicines]
        self.medicine_combo = ttk.Combobox(select_frame, values=med_names, width=40, state="readonly")
        self.medicine_combo.grid(row=0, column=1, padx=10)

        tk.Label(select_frame, text="Quantity:", font=FONT_NORMAL, bg=CARD_BG, fg=TEXT_LIGHT).grid(
            row=0, column=2, sticky="w", padx=(10, 0))
        self.bill_qty_entry = tk.Entry(select_frame, font=FONT_NORMAL, width=8, bg="#0f0f0f",
                                        fg=TEXT_LIGHT, insertbackground=TEXT_LIGHT, relief="flat")
        self.bill_qty_entry.grid(row=0, column=3, padx=10, ipady=3)

        make_button(select_frame, "Add to Cart", ACCENT, self.add_to_cart).grid(
            row=0, column=4, padx=10)

        cart_frame = tk.Frame(self.content, bg=APP_BG)
        cart_frame.pack(fill="both", expand=True, padx=30)

        cols = ("medicine_id", "name", "quantity", "unit_price", "subtotal")
        self.cart_tree = ttk.Treeview(cart_frame, columns=cols, show="headings", height=8)
        for c in cols:
            self.cart_tree.heading(c, text=c.replace("_", " ").title())
            self.cart_tree.column(c, width=130, anchor="center")
        self.cart_tree.pack(fill="both", expand=True, side="left")

        scrollbar = ttk.Scrollbar(cart_frame, orient="vertical", command=self.cart_tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.cart_tree.configure(yscrollcommand=scrollbar.set)

        bottom_frame = tk.Frame(self.content, bg=APP_BG)
        bottom_frame.pack(fill="x", padx=30, pady=15)

        self.total_label = tk.Label(bottom_frame, text="Total: Rs.0.00",
                                      font=("Segoe UI", 13, "bold"), bg=APP_BG, fg=ACCENT)
        self.total_label.pack(side="left")

        make_button(bottom_frame, "Remove Selected", BTN_DELETE_BG, self.remove_from_cart,
                     fg="#ffffff").pack(side="right", padx=5)
        make_button(bottom_frame, "Generate Bill", BTN_RESTOCK_BG, self.generate_bill).pack(
            side="right", padx=5)

    def add_to_cart(self):
        selection = self.medicine_combo.get()
        if not selection:
            messagebox.showwarning("Billing", "Please select a medicine.")
            return
        try:
            qty = int(self.bill_qty_entry.get().strip())
            if qty <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Billing", "Enter a valid quantity.")
            return

        medicine_id = int(selection.split(" - ")[0])
        medicine = dm.get_medicine_by_id(medicine_id)
        if not medicine:
            messagebox.showerror("Billing", "Medicine not found.")
            return
        if qty > medicine["quantity"]:
            messagebox.showerror("Billing", f'Insufficient stock. Available: {medicine["quantity"]}')
            return

        subtotal = qty * float(medicine["unit_price"])
        self.cart_items.append({
            "medicine_id": medicine_id,
            "medicine_name": medicine["name"],
            "quantity": qty,
            "unit_price": float(medicine["unit_price"]),
            "subtotal": subtotal
        })
        self.refresh_cart()
        self.bill_qty_entry.delete(0, tk.END)

    def remove_from_cart(self):
        selection = self.cart_tree.selection()
        if not selection:
            return
        index = self.cart_tree.index(selection[0])
        del self.cart_items[index]
        self.refresh_cart()

    def refresh_cart(self):
        for row in self.cart_tree.get_children():
            self.cart_tree.delete(row)
        total = 0
        for item in self.cart_items:
            self.cart_tree.insert("", "end", values=(
                item["medicine_id"], item["medicine_name"], item["quantity"],
                f'{item["unit_price"]:.2f}', f'{item["subtotal"]:.2f}'
            ))
            total += item["subtotal"]
        self.total_label.config(text=f"Total: Rs.{total:.2f}")

    def generate_bill(self):
        if not self.cart_items:
            messagebox.showwarning("Billing", "Cart is empty.")
            return
        customer_name = self.customer_name_entry.get().strip() or "Walk-in Customer"
        customer_phone = self.customer_phone_entry.get().strip()
        try:
            invoice_no, sale_id, total = dm.create_sale(customer_name, customer_phone, self.cart_items)
            messagebox.showinfo("Bill Generated",
                                 f"Invoice: {invoice_no}\nCustomer: {customer_name}\n"
                                 f"Total Amount: Rs.{float(total):.2f}")
            self.cart_items = []
            self.show_billing()
        except ConnectionError as e:
            messagebox.showerror("Database Error", str(e))
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate bill: {e}")

    # ==============================================================
    # STOCK MANAGEMENT
    # ==============================================================
    def show_stock(self):
        self.clear_content()
        tk.Label(self.content, text="Stock Management", font=FONT_HEADING, bg=APP_BG,
                  fg=ACCENT).pack(anchor="w", padx=30, pady=(25, 10))

        form_frame = tk.LabelFrame(self.content, text="Adjust Stock", font=FONT_NORMAL,
                                     bg=CARD_BG, fg=ACCENT, padx=15, pady=15)
        form_frame.pack(fill="x", padx=30)

        tk.Label(form_frame, text="Medicine:", font=FONT_NORMAL, bg=CARD_BG, fg=TEXT_LIGHT).grid(
            row=0, column=0, sticky="w")
        self.stock_medicines = dm.get_all_medicines()
        med_names = [f'{m["id"]} - {m["name"]} (Stock: {m["quantity"]})' for m in self.stock_medicines]
        self.stock_combo = ttk.Combobox(form_frame, values=med_names, width=40, state="readonly")
        self.stock_combo.grid(row=0, column=1, padx=10)

        tk.Label(form_frame, text="Quantity Change (+/-):", font=FONT_NORMAL, bg=CARD_BG,
                  fg=TEXT_LIGHT).grid(row=0, column=2, sticky="w", padx=(10, 0))
        self.stock_qty_entry = tk.Entry(form_frame, font=FONT_NORMAL, width=10, bg="#0f0f0f",
                                         fg=TEXT_LIGHT, insertbackground=TEXT_LIGHT, relief="flat")
        self.stock_qty_entry.grid(row=0, column=3, padx=10, ipady=3)

        make_button(form_frame, "Apply Adjustment", ACCENT, self.apply_stock_adjustment).grid(
            row=0, column=4, padx=10)

        table_frame = tk.Frame(self.content, bg=APP_BG)
        table_frame.pack(fill="both", expand=True, padx=30, pady=20)

        cols = ("id", "name", "category", "quantity", "reorder_level", "unit_price")
        self.stock_tree = ttk.Treeview(table_frame, columns=cols, show="headings", height=15)
        for c in cols:
            self.stock_tree.heading(c, text=c.replace("_", " ").title())
            self.stock_tree.column(c, width=140, anchor="center")
        self.stock_tree.tag_configure("alert", foreground=ALERT_RED)
        self.stock_tree.tag_configure("normal", foreground=TEXT_LIGHT)
        self.stock_tree.pack(fill="both", expand=True, side="left")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.stock_tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.stock_tree.configure(yscrollcommand=scrollbar.set)

        self.load_stock_table()

    def apply_stock_adjustment(self):
        selection = self.stock_combo.get()
        if not selection:
            messagebox.showwarning("Stock", "Please select a medicine.")
            return
        try:
            change = int(self.stock_qty_entry.get().strip())
        except ValueError:
            messagebox.showerror("Stock", "Enter a valid integer quantity (e.g. 10 or -5).")
            return

        medicine_id = int(selection.split(" - ")[0])
        try:
            dm.adjust_stock(medicine_id, change)
            messagebox.showinfo("Stock", "Stock updated successfully.")
            self.show_stock()
        except ConnectionError as e:
            messagebox.showerror("Database Error", str(e))

    def load_stock_table(self):
        for row in self.stock_tree.get_children():
            self.stock_tree.delete(row)
        meds = dm.get_all_medicines()
        for m in meds:
            tag = "alert" if m["quantity"] <= m["reorder_level"] else "normal"
            self.stock_tree.insert("", "end", values=(
                m["id"], m["name"], m["category"], m["quantity"],
                m["reorder_level"], f'{float(m["unit_price"]):.2f}'
            ), tags=(tag,))

    # ==============================================================
    # SALES HISTORY
    # ==============================================================
    def show_sales_history(self):
        self.clear_content()
        tk.Label(self.content, text="Sales History", font=FONT_HEADING, bg=APP_BG,
                  fg=ACCENT).pack(anchor="w", padx=30, pady=(25, 10))

        search_frame = tk.Frame(self.content, bg=APP_BG)
        search_frame.pack(fill="x", padx=30)
        tk.Label(search_frame, text="Search (Invoice/Customer):", font=FONT_NORMAL, bg=APP_BG,
                  fg=TEXT_LIGHT).pack(side="left")
        self.sales_search_entry = tk.Entry(search_frame, font=FONT_NORMAL, width=25, bg="#0f0f0f",
                                            fg=TEXT_LIGHT, insertbackground=TEXT_LIGHT, relief="flat")
        self.sales_search_entry.pack(side="left", padx=8, ipady=3)
        self.sales_search_entry.bind("<KeyRelease>", lambda e: self.load_sales_history())

        table_frame = tk.Frame(self.content, bg=APP_BG)
        table_frame.pack(fill="both", expand=True, padx=30, pady=15)

        cols = ("id", "invoice_no", "customer_name", "customer_phone", "total_amount", "sale_date")
        self.sales_tree = ttk.Treeview(table_frame, columns=cols, show="headings", height=12)
        for c in cols:
            self.sales_tree.heading(c, text=c.replace("_", " ").title())
            self.sales_tree.column(c, width=140, anchor="center")
        self.sales_tree.pack(fill="both", expand=True, side="left")
        self.sales_tree.bind("<Double-1>", self.view_sale_details)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.sales_tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.sales_tree.configure(yscrollcommand=scrollbar.set)

        tk.Label(self.content, text="Double-click an invoice to view its items.",
                  font=("Segoe UI", 9), bg=APP_BG, fg=TEXT_MUTED).pack(anchor="w", padx=30)

        self.load_sales_history()

    def load_sales_history(self):
        for row in self.sales_tree.get_children():
            self.sales_tree.delete(row)
        keyword = self.sales_search_entry.get().strip()
        sales = dm.search_sales(keyword) if keyword else dm.get_all_sales()
        for s in sales:
            self.sales_tree.insert("", "end", values=(
                s["id"], s["invoice_no"], s["customer_name"], s["customer_phone"] or "-",
                f'{float(s["total_amount"]):.2f}', s["sale_date"]
            ))

    def view_sale_details(self, event):
        selection = self.sales_tree.selection()
        if not selection:
            return
        values = self.sales_tree.item(selection[0], "values")
        sale_id = int(values[0])
        items = dm.get_sale_items(sale_id)

        win = tk.Toplevel(self)
        win.title(f"Invoice {values[1]} - Details")
        win.geometry("500x300")
        win.configure(bg=APP_BG)

        cols = ("medicine_name", "quantity", "unit_price", "subtotal")
        tree = ttk.Treeview(win, columns=cols, show="headings", height=10)
        for c in cols:
            tree.heading(c, text=c.replace("_", " ").title())
            tree.column(c, width=110, anchor="center")
        tree.pack(fill="both", expand=True, padx=10, pady=10)

        for item in items:
            tree.insert("", "end", values=(
                item["medicine_name"], item["quantity"],
                f'{float(item["unit_price"]):.2f}', f'{float(item["subtotal"]):.2f}'
            ))

    # ==============================================================
    # REPORTS
    # ==============================================================
    def show_reports(self):
        self.clear_content()
        tk.Label(self.content, text="Reports", font=FONT_HEADING, bg=APP_BG, fg=ACCENT).pack(
            anchor="w", padx=30, pady=(25, 10))

        summary = dm.get_total_sales_summary()
        inventory = dm.get_inventory_value()

        summary_frame = tk.Frame(self.content, bg=CARD_BG, highlightbackground=BORDER_COLOR,
                                   highlightthickness=1)
        summary_frame.pack(fill="x", padx=30, pady=10)
        tk.Label(summary_frame, text="Overall Summary", font=FONT_SUB, bg=CARD_BG, fg=ACCENT).pack(
            anchor="w", padx=15, pady=(10, 5))
        tk.Label(summary_frame,
                  text=f'Total Invoices: {summary["total_invoices"]}   |   '
                       f'Total Revenue: Rs.{float(summary["total_revenue"]):.2f}   |   '
                       f'Inventory Value: Rs.{float(inventory["inventory_value"]):.2f}   |   '
                       f'Total Units in Stock: {inventory["total_units"]}',
                  font=FONT_NORMAL, bg=CARD_BG, fg=TEXT_LIGHT).pack(anchor="w", padx=15, pady=(0, 10))

        tk.Label(self.content, text="Top Selling Medicines", font=FONT_SUB, bg=APP_BG,
                  fg=ACCENT).pack(anchor="w", padx=30, pady=(15, 5))

        table_frame = tk.Frame(self.content, bg=APP_BG)
        table_frame.pack(fill="both", expand=True, padx=30, pady=(0, 20))

        cols = ("medicine_name", "total_qty_sold", "total_revenue")
        tree = ttk.Treeview(table_frame, columns=cols, show="headings", height=10)
        for c in cols:
            tree.heading(c, text=c.replace("_", " ").title())
            tree.column(c, width=180, anchor="center")
        tree.pack(fill="both", expand=True, side="left")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
        scrollbar.pack(side="right", fill="y")
        tree.configure(yscrollcommand=scrollbar.set)

        for item in dm.get_top_selling_medicines():
            tree.insert("", "end", values=(
                item["medicine_name"], item["total_qty_sold"], f'{float(item["total_revenue"]):.2f}'
            ))

    # ==============================================================
    # LOW STOCK ALERT
    # ==============================================================
    def show_low_stock(self):
        self.clear_content()
        tk.Label(self.content, text="Low Stock Alert", font=FONT_HEADING, bg=APP_BG,
                  fg=ALERT_RED).pack(anchor="w", padx=30, pady=(25, 10))

        table_frame = tk.Frame(self.content, bg=APP_BG)
        table_frame.pack(fill="both", expand=True, padx=30, pady=10)

        cols = ("id", "name", "category", "quantity", "reorder_level", "manufacturer")
        tree = ttk.Treeview(table_frame, columns=cols, show="headings", height=15)
        for c in cols:
            tree.heading(c, text=c.replace("_", " ").title())
            tree.column(c, width=150, anchor="center")
        tree.tag_configure("alert", foreground=ALERT_RED)
        tree.pack(fill="both", expand=True, side="left")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
        scrollbar.pack(side="right", fill="y")
        tree.configure(yscrollcommand=scrollbar.set)

        low_stock = dm.get_low_stock_medicines()
        for m in low_stock:
            tree.insert("", "end", values=(
                m["id"], m["name"], m["category"], m["quantity"],
                m["reorder_level"], m["manufacturer"]
            ), tags=("alert",))

        if not low_stock:
            tk.Label(self.content, text="No low stock items. All good!", font=FONT_NORMAL,
                      bg=APP_BG, fg=ACCENT).pack(padx=30, pady=10)

    # ==============================================================
    # EXPIRY ALERT
    # ==============================================================
    def show_expiry_alert(self):
        self.clear_content()
        tk.Label(self.content, text="Expiry Alert (within 90 days)", font=FONT_HEADING, bg=APP_BG,
                  fg=ALERT_RED).pack(anchor="w", padx=30, pady=(25, 10))

        table_frame = tk.Frame(self.content, bg=APP_BG)
        table_frame.pack(fill="both", expand=True, padx=30, pady=10)

        cols = ("id", "name", "batch_no", "quantity", "expiry_date", "days_left")
        tree = ttk.Treeview(table_frame, columns=cols, show="headings", height=15)
        for c in cols:
            tree.heading(c, text=c.replace("_", " ").title())
            tree.column(c, width=150, anchor="center")
        tree.tag_configure("alert", foreground=ALERT_RED)
        tree.pack(fill="both", expand=True, side="left")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
        scrollbar.pack(side="right", fill="y")
        tree.configure(yscrollcommand=scrollbar.set)

        expiring = dm.get_expiring_medicines(90)
        for m in expiring:
            days_left = m["days_left"]
            status = "EXPIRED" if days_left is not None and days_left < 0 else str(days_left)
            tree.insert("", "end", values=(
                m["id"], m["name"], m["batch_no"], m["quantity"], m["expiry_date"], status
            ), tags=("alert",))

        if not expiring:
            tk.Label(self.content, text="No medicines expiring soon.", font=FONT_NORMAL,
                      bg=APP_BG, fg=ACCENT).pack(padx=30, pady=10)


# ======================================================================
# ENTRY POINT
# ======================================================================
if __name__ == "__main__":
    try:
        # Quick sanity check of DB connection before showing the login window
        dm.get_all_medicines()
    except ConnectionError as e:
        import sys
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror(
            "Database Connection Error",
            f"{e}\n\nPlease make sure:\n"
            f"1. MySQL server is running\n"
            f"2. database.sql has been imported\n"
            f"3. DB_CONFIG in data_manager.py is correct"
        )
        sys.exit(1)

    app = LoginWindow()
    app.mainloop()
