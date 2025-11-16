import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import csv, os, json
from datetime import datetime
import locale
import matplotlib.pyplot as plt
from collections import defaultdict, OrderedDict

# ----------------- Configuration / Theme -----------------
FILE_NAME = "expenses.csv"
CATS_FILE = "categories.json"

# Purple Gradient-inspired theme
THEME = {
    "sidebar_bg": "#5e35b1",
    "sidebar_fg": "#ffffff",
    "main_bg": "#f8f3ff",
    "card_bg": "#ffffff",
    "accent": "#7e57c2",
    "muted": "#8a7aa7",
    "font": ("Segoe UI", 10)
}

DEFAULT_CATEGORIES = ["Food", "Travel", "Shopping", "Bills", "Entertainment", "Health", "Other"]

locale.setlocale(locale.LC_ALL, "")

# ----------------- Utilities -----------------
def ensure_files():
    if not os.path.exists(FILE_NAME):
        with open(FILE_NAME, "w", newline='', encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Date", "Category", "Amount", "Note"])
    if not os.path.exists(CATS_FILE):
        with open(CATS_FILE, "w", encoding="utf-8") as f:
            json.dump(DEFAULT_CATEGORIES, f, indent=2)

def load_categories():
    try:
        with open(CATS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return DEFAULT_CATEGORIES.copy()

def save_categories(cats):
    with open(CATS_FILE, "w", encoding="utf-8") as f:
        json.dump(cats, f, indent=2)

def add_expense_row(date, category, amount, note=""):
    with open(FILE_NAME, "a", newline='', encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([date, category, f"{float(amount):.2f}", note])

def read_expenses():
    rows = []
    with open(FILE_NAME, "r", newline='', encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for r in reader:
            r["Amount"] = float(r["Amount"])
            rows.append(r)
    return rows

def currency(x):
    try:
        return locale.currency(x, grouping=True)
    except:
        return f"₹{x:,.2f}"

# ----------------- Main App -----------------
class ExpenseApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Expense Dashboard")
        self.geometry("950x600")
        self.configure(bg=THEME["main_bg"])

        ensure_files()
        self.categories = load_categories()

        self._build_ui()
        self.refresh_all()

    # Layout
    def _build_ui(self):
        self.sidebar = tk.Frame(self, bg=THEME["sidebar_bg"], width=200)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        self.main_area = tk.Frame(self, bg=THEME["main_bg"])
        self.main_area.pack(side="right", expand=True, fill="both")

        self._build_sidebar()
        self._build_pages()

    # Sidebar (text buttons only)
    def _build_sidebar(self):
        tk.Label(self.sidebar, text="Expenzo", font=("Segoe UI", 16, "bold"),
                 bg=THEME["sidebar_bg"], fg="white").pack(pady=20)

        btns = [
            ("Dashboard", self.show_dashboard),
            ("Add Expense", self.show_add),
            ("View Expenses", self.show_view),
            ("Charts", self.show_charts),
            ("Exit", self.quit)
        ]

        for text, cmd in btns:
            tk.Button(self.sidebar, text=text, command=cmd,
                      bg=THEME["sidebar_bg"], fg="white", relief="flat",
                      activebackground=THEME["accent"],
                      anchor="w", padx=20).pack(fill="x", pady=5)

        tk.Button(self.sidebar, text="+ Add Category", bg="#6a3fc0", fg="white",
                  relief="flat", command=self.add_category_dialog).pack(pady=20)

    # Pages container
    def _build_pages(self):
        self.pages = {}
        for name in ("dashboard", "add", "view", "charts"):
            frame = tk.Frame(self.main_area, bg=THEME["main_bg"])
            frame.place(relwidth=1, relheight=1)
            self.pages[name] = frame

        self._build_dashboard_page()
        self._build_add_page()
        self._build_view_page()
        self._build_charts_page()

        self.show_dashboard()

    # Dashboard
    def _build_dashboard_page(self):
        f = self.pages["dashboard"]

        tk.Label(f, text="Overview", font=("Segoe UI", 16, "bold"),
                 bg=THEME["main_bg"]).pack(anchor="nw", padx=20, pady=20)

        cards = tk.Frame(f, bg=THEME["main_bg"])
        cards.pack(anchor="nw", padx=20)

        self.card_total = self._make_card(cards, "Total Spent")
        self.card_month = self._make_card(cards, "This Month")
        self.card_top = self._make_card(cards, "Top Category")

        self.card_total.pack(side="left", padx=10)
        self.card_month.pack(side="left", padx=10)
        self.card_top.pack(side="left", padx=10)

        tk.Label(f, text="Recent Expenses", font=("Segoe UI", 12, "bold"),
                 bg=THEME["main_bg"]).pack(anchor="nw", padx=20, pady=10)

        self.recent_tree = ttk.Treeview(f, columns=("Date","Category","Amount"), show="headings", height=8)
        for c in ("Date","Category","Amount"):
            self.recent_tree.heading(c, text=c)
        self.recent_tree.pack(fill="x", padx=20, pady=10)

    def _make_card(self, parent, title):
        frame = tk.Frame(parent, bg="white", width=200, height=90)
        frame.pack_propagate(False)
        tk.Label(frame, text=title, bg="white", fg=THEME["muted"]).pack(anchor="nw", padx=10, pady=10)
        tk.Label(frame, text="₹0.00", bg="white", fg="black",
                 font=("Segoe UI", 14, "bold")).pack(anchor="nw", padx=10)
        return frame

    # Add Expense Page
    def _build_add_page(self):
        f = self.pages["add"]

        tk.Label(f, text="Add Expense", font=("Segoe UI", 16, "bold"),
                 bg=THEME["main_bg"]).pack(anchor="nw", padx=20, pady=20)

        form = tk.Frame(f, bg=THEME["main_bg"])
        form.pack(anchor="nw", padx=20)

        # Date
        tk.Label(form, text="Date", bg=THEME["main_bg"]).grid(row=0, column=0, pady=5)
        self.date_var = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        tk.Entry(form, textvariable=self.date_var).grid(row=0, column=1, pady=5)

        # Category
        tk.Label(form, text="Category", bg=THEME["main_bg"]).grid(row=1, column=0)
        self.cat_var = tk.StringVar()
        self.combo_cat = ttk.Combobox(form, textvariable=self.cat_var, values=self.categories, state="readonly")
        self.combo_cat.grid(row=1, column=1, pady=5)
        self.combo_cat.current(0)

        # Amount
        tk.Label(form, text="Amount", bg=THEME["main_bg"]).grid(row=2, column=0)
        self.amount_var = tk.StringVar()
        tk.Entry(form, textvariable=self.amount_var).grid(row=2, column=1, pady=5)

        # Note
        tk.Label(form, text="Note", bg=THEME["main_bg"]).grid(row=3, column=0)
        self.note_var = tk.StringVar()
        tk.Entry(form, textvariable=self.note_var).grid(row=3, column=1, pady=5)

        tk.Button(form, text="Add Expense", bg=THEME["accent"], fg="white",
                  relief="flat", command=self.on_add_expense).grid(row=4, columnspan=2, pady=15)

    # View Page
    def _build_view_page(self):
        f = self.pages["view"]

        tk.Label(f, text="All Expenses", font=("Segoe UI", 16, "bold"),
                 bg=THEME["main_bg"]).pack(anchor="nw", padx=20, pady=20)

        self.view_tree = ttk.Treeview(f, columns=("Date","Category","Amount","Note"), show="headings", height=20)
        for c in ("Date","Category","Amount","Note"):
            self.view_tree.heading(c, text=c)
        self.view_tree.pack(fill="both", padx=20, pady=20)

    # Charts Page
    def _build_charts_page(self):
        f = self.pages["charts"]

        tk.Label(f, text="Charts", font=("Segoe UI", 16, "bold"),
                 bg=THEME["main_bg"]).pack(anchor="nw", padx=20, pady=20)

        tk.Button(f, text="Category Pie Chart", bg=THEME["accent"], fg="white",
                  relief="flat", command=self.plot_pie).pack(pady=10)

        tk.Button(f, text="Monthly Bar Chart", bg=THEME["accent"], fg="white",
                  relief="flat", command=self.plot_monthly_bar).pack(pady=10)

    # Page Switching
    def show_dashboard(self):
        self._switch("dashboard")
        self.refresh_dashboard()

    def show_add(self):
        self._switch("add")

    def show_view(self):
        self._switch("view")
        self.refresh_view_table()

    def show_charts(self):
        self._switch("charts")

    def _switch(self, name):
        for p in self.pages.values():
            p.place_forget()
        self.pages[name].place(relwidth=1, relheight=1)

    # Logic
    def on_add_expense(self):
        dt = self.date_var.get()
        cat = self.cat_var.get()
        amt = self.amount_var.get()
        note = self.note_var.get()

        try:
            datetime.strptime(dt, "%Y-%m-%d")
        except:
            messagebox.showerror("Invalid", "Date must be YYYY-MM-DD")
            return

        try:
            amt = float(amt)
        except:
            messagebox.showerror("Invalid", "Amount must be a number")
            return

        add_expense_row(dt, cat, amt, note)
        messagebox.showinfo("Success", "Expense added.")

        self.amount_var.set("")
        self.note_var.set("")
        self.refresh_all()

    def add_category_dialog(self):
        name = simpledialog.askstring("Add Category", "Enter new category:")
        if name and name not in self.categories:
            self.categories.append(name)
            save_categories(self.categories)
            self.combo_cat['values'] = self.categories

    # Refresh Functions
    def refresh_all(self):
        self.refresh_dashboard()
        self.refresh_view_table()

    def refresh_dashboard(self):
        rows = read_expenses()

        total = sum(r["Amount"] for r in rows)
        month = datetime.now().strftime("%Y-%m")
        month_total = sum(r["Amount"] for r in rows if r["Date"].startswith(month))

        cat_totals = defaultdict(float)
        for r in rows:
            cat_totals[r["Category"]] += r["Amount"]

        top_cat = max(cat_totals, key=cat_totals.get) if cat_totals else "—"

        # Update card values
        for frame, val in zip(
            [self.card_total, self.card_month, self.card_top],
            [currency(total), currency(month_total), top_cat]
        ):
            for widget in frame.winfo_children():
                widget.destroy()

        # Redraw cards
        labels = ["Total Spent", "This Month", "Top Category"]
        values = [currency(total), currency(month_total), top_cat]

        for frame, title, value in zip(
            [self.card_total, self.card_month, self.card_top],
            labels,
            values
        ):
            tk.Label(frame, text=title, bg="white", fg=THEME["muted"]).pack(anchor="nw", padx=10, pady=10)
            tk.Label(frame, text=value, bg="white", fg="black",
                     font=("Segoe UI", 14, "bold")).pack(anchor="nw", padx=10)

        # Recent table
        for r in self.recent_tree.get_children():
            self.recent_tree.delete(r)

        last = sorted(rows, key=lambda x: x["Date"], reverse=True)[:8]
        for r in last:
            self.recent_tree.insert("", "end", values=(r["Date"], r["Category"], currency(r["Amount"])))

    def refresh_view_table(self):
        rows = read_expenses()
        for r in self.view_tree.get_children():
            self.view_tree.delete(r)

        for r in sorted(rows, key=lambda x: x["Date"], reverse=True):
            self.view_tree.insert(
                "", "end",
                values=(
                    r.get("Date", ""),
                    r.get("Category", ""),
                    currency(r.get("Amount", 0)),
                    r.get("Note", "")
                )
            )


    # Charts
    def plot_pie(self):
        rows = read_expenses()
        by_cat = defaultdict(float)
        for r in rows:
            by_cat[r["Category"]] += r["Amount"]

        if not by_cat:
            messagebox.showinfo("No Data", "No expenses yet.")
            return

        plt.figure(figsize=(6,6))
        plt.pie(by_cat.values(), labels=by_cat.keys(), autopct="%1.1f%%")
        plt.title("Spending by Category")
        plt.show()

    def plot_monthly_bar(self):
        rows = read_expenses()
        by_month = defaultdict(float)

        for r in rows:
            m = r["Date"][:7]
            by_month[m] += r["Amount"]

        ordered = OrderedDict(sorted(by_month.items()))

        plt.figure(figsize=(8,4))
        plt.bar(ordered.keys(), ordered.values())
        plt.xticks(rotation=45)
        plt.title("Monthly Spending")
        plt.tight_layout()
        plt.show()


# Run App
if __name__ == "__main__":
    app = ExpenseApp()
    app.mainloop()
