import tkinter as tk
from tkinter import ttk, messagebox
from database import DatabaseHandler
from datetime import date
from collections import defaultdict
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

BG = "#eef2f7"
HEADER = "#1f2937"
CARD = "#ffffff"
TEXT = "#111827"
MUTED = "#6b7280"
GREEN = "#16a34a"
RED = "#dc2626"
BLUE = "#2563eb"


class FinanceManagerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Personal Finance Manager")
        self.root.geometry("1200x750")
        self.root.configure(bg=BG)

        self.db = DatabaseHandler()
        self.selected_tx_id = None

        self.setup_style()
        self.build_layout()

    # ---------------- STYLE ----------------
    def setup_style(self):
        style = ttk.Style()
        style.theme_use("default")

        style.configure("TLabel", font=("Segoe UI", 10))
        style.configure("Header.TLabel", font=("Segoe UI", 16, "bold"),
                        background=HEADER, foreground="white")
        style.configure("Title.TLabel", font=("Segoe UI", 13, "bold"))
        style.configure("TButton", font=("Segoe UI", 10), padding=6)
        style.configure("Treeview", rowheight=26)

    # ---------------- LAYOUT ----------------
    def build_layout(self):
        header = tk.Frame(self.root, bg=HEADER, height=60)
        header.pack(fill="x")
        ttk.Label(header, text="Personal Finance Manager",
                  style="Header.TLabel").pack(padx=20, pady=15, anchor="w")

        self.tabs = ttk.Notebook(self.root)
        self.tabs.pack(fill="both", expand=True, padx=15, pady=15)

        self.dashboard_tab = tk.Frame(self.tabs, bg=BG)
        self.transaction_tab = tk.Frame(self.tabs, bg=BG)
        self.budget_tab = tk.Frame(self.tabs, bg=BG)

        self.tabs.add(self.dashboard_tab, text="Dashboard")
        self.tabs.add(self.transaction_tab, text="Transactions")
        self.tabs.add(self.budget_tab, text="Budgets")

        self.dashboard_view()
        self.transaction_view()
        self.budget_view()

    # ---------------- DASHBOARD ----------------
    def dashboard_view(self):
        top = tk.Frame(self.dashboard_tab, bg=BG)
        top.pack(fill="x", pady=20)

        self.balance_lbl = self.info_box(top, "Current Balance", BLUE)
        self.income_lbl = self.info_box(top, "Total Income", GREEN)
        self.expense_lbl = self.info_box(top, "Total Expense", RED)

        charts = tk.Frame(self.dashboard_tab, bg=BG)
        charts.pack(fill="both", expand=True)

        self.pie_frame = tk.Frame(charts, bg=CARD)
        self.pie_frame.pack(side="left", fill="both", expand=True, padx=10, pady=10)

        self.bar_frame = tk.Frame(charts, bg=CARD)
        self.bar_frame.pack(side="right", fill="both", expand=True, padx=10, pady=10)

        self.update_dashboard()

    def info_box(self, parent, title, color):
        box = tk.Frame(parent, bg=CARD, padx=25, pady=18)
        box.pack(side="left", expand=True, padx=10)
        tk.Label(box, text=title, bg=CARD, fg=MUTED).pack()
        lbl = tk.Label(box, text="₹0.00", bg=CARD, fg=color,
                       font=("Segoe UI", 16, "bold"))
        lbl.pack(pady=6)
        return lbl

    def update_dashboard(self):
        tx = self.db.get_transactions()
        income = sum(t[1] for t in tx if t[3] == "Income")
        expense = sum(t[1] for t in tx if t[3] == "Expense")

        self.balance_lbl.config(text=f"₹{income - expense:.2f}")
        self.income_lbl.config(text=f"₹{income:.2f}")
        self.expense_lbl.config(text=f"₹{expense:.2f}")

        self.draw_charts(tx, income, expense)

    def draw_charts(self, tx, income, expense):
        for frame in (self.pie_frame, self.bar_frame):
            for w in frame.winfo_children():
                w.destroy()

        data = defaultdict(float)
        for t in tx:
            if t[3] == "Expense":
                data[t[2]] += t[1]

        if data:
            fig, ax = plt.subplots(figsize=(4, 4))
            ax.pie(data.values(), labels=data.keys(), autopct="%1.1f%%")
            FigureCanvasTkAgg(fig, self.pie_frame).get_tk_widget().pack(fill="both", expand=True)
            plt.close(fig)

        fig2, ax2 = plt.subplots(figsize=(4, 3))
        ax2.bar(["Income", "Expense"], [income, expense])
        FigureCanvasTkAgg(fig2, self.bar_frame).get_tk_widget().pack(fill="both", expand=True)
        plt.close(fig2)

    # ---------------- TRANSACTIONS ----------------
    def transaction_view(self):
        container = tk.Frame(self.transaction_tab)
        container.pack(fill="both", expand=True)

        form = tk.Frame(container, padx=25, pady=25)
        form.pack(side="left", fill="y")

        table = tk.Frame(container, bg=CARD, padx=15, pady=15)
        table.pack(side="right", fill="both", expand=True)

        ttk.Label(form, text="Transaction Entry", style="Title.TLabel").pack(pady=10)

        ttk.Label(form, text="Amount").pack(anchor="w")
        self.tr_amount = ttk.Entry(form)
        self.tr_amount.pack(fill="x", pady=5)

        ttk.Label(form, text="Category").pack(anchor="w")
        self.tr_category = ttk.Combobox(form, values=self.db.get_categories(), state="readonly")
        self.tr_category.pack(fill="x", pady=5)

        ttk.Label(form, text="Type").pack(anchor="w")
        self.tr_type = ttk.Combobox(form, values=["Income", "Expense"], state="readonly")
        self.tr_type.pack(fill="x", pady=5)

        self.btn_add = ttk.Button(form, text="Add", command=self.add_transaction)
        self.btn_update = ttk.Button(form, text="Update", command=self.update_transaction, state="disabled")
        self.btn_delete = ttk.Button(form, text="Delete", command=self.delete_transaction, state="disabled")

        for b in (self.btn_add, self.btn_update, self.btn_delete):
            b.pack(fill="x", pady=4)

        self.tr_list = ttk.Treeview(
            table,
            columns=("ID", "Amount", "Category", "Type", "Date"),
            show="headings"
        )
        for col in ("ID", "Amount", "Category", "Type", "Date"):
            self.tr_list.heading(col, text=col)
            self.tr_list.column(col, anchor="center")

        self.tr_list.pack(fill="both", expand=True)
        self.tr_list.bind("<<TreeviewSelect>>", self.on_transaction_select)

        self.load_transactions()

    # ---------------- VALIDATION ----------------
    def validate_transaction(self):
        if not self.tr_amount.get() or not self.tr_category.get() or not self.tr_type.get():
            messagebox.showerror("Error", "All fields are required")
            return None
        try:
            amount = float(self.tr_amount.get())
            if amount <= 0:
                messagebox.showerror("Error", "Amount must be greater than zero")
                return None
            return amount
        except ValueError:
            messagebox.showerror("Error", "Amount must be a valid number")
            return None

    def clear_form(self):
        self.tr_amount.delete(0, tk.END)
        self.tr_category.set("")
        self.tr_type.set("")
        self.selected_tx_id = None
        self.btn_update.config(state="disabled")
        self.btn_delete.config(state="disabled")

    def on_transaction_select(self, event):
        selected = self.tr_list.selection()
        if not selected:
            return

        values = self.tr_list.item(selected[0], "values")
        self.selected_tx_id = int(values[0])

        self.tr_amount.delete(0, tk.END)
        self.tr_amount.insert(0, values[1].replace("₹", ""))
        self.tr_category.set(values[2])
        self.tr_type.set(values[3])

        self.btn_update.config(state="normal")
        self.btn_delete.config(state="normal")

    def add_transaction(self):
        amount = self.validate_transaction()
        if amount is None:
            return
        self.db.add_transaction(amount, self.tr_category.get(), self.tr_type.get(), date.today())
        self.load_transactions()
        self.update_dashboard()
        self.clear_form()
        messagebox.showinfo("Success", "Transaction added")

    def update_transaction(self):
        if self.selected_tx_id is None:
            messagebox.showerror("Error", "Select a transaction first")
            return
        amount = self.validate_transaction()
        if amount is None:
            return
        self.db.update_transaction(self.selected_tx_id, amount,
                                   self.tr_category.get(), self.tr_type.get())
        self.load_transactions()
        self.update_dashboard()
        self.clear_form()
        messagebox.showinfo("Success", "Transaction updated")

    def delete_transaction(self):
        if self.selected_tx_id is None:
            messagebox.showerror("Error", "Select a transaction first")
            return
        self.db.delete_transaction(self.selected_tx_id)
        self.load_transactions()
        self.update_dashboard()
        self.clear_form()
        messagebox.showinfo("Success", "Transaction deleted")

    def load_transactions(self):
        self.tr_list.delete(*self.tr_list.get_children())
        for t in self.db.get_transactions():
            self.tr_list.insert("", "end",
                                values=(t[0], f"₹{t[1]:.2f}", t[2], t[3], t[4]))

    # ---------------- BUDGET ----------------
    def budget_view(self):
        wrapper = tk.Frame(self.budget_tab)
        wrapper.pack(fill="both", expand=True)

        card = tk.Frame(wrapper, bg=CARD, padx=30, pady=30)
        card.pack(padx=40, pady=40, fill="both", expand=True)

        ttk.Label(card, text="Budget Management", style="Title.TLabel").pack(pady=10)

        ttk.Label(card, text="Category").pack(anchor="w")
        self.budget_cat = ttk.Combobox(card, values=self.db.get_categories(), state="readonly")
        self.budget_cat.pack(fill="x", pady=6)

        ttk.Label(card, text="Monthly Limit").pack(anchor="w")
        self.budget_limit = ttk.Entry(card)
        self.budget_limit.pack(fill="x", pady=6)

        ttk.Button(card, text="Save / Update Budget", command=self.set_budget).pack(pady=6)
        ttk.Button(card, text="Delete Budget", command=self.delete_budget).pack(pady=6)

        self.budget_list = ttk.Treeview(card, columns=("Category", "Limit"), show="headings")
        self.budget_list.heading("Category", text="Category")
        self.budget_list.heading("Limit", text="Monthly Limit")
        self.budget_list.pack(fill="both", expand=True, pady=10)

        self.budget_list.bind("<<TreeviewSelect>>", self.on_budget_select)

        self.load_budgets()

    def on_budget_select(self, event):
        selected = self.budget_list.selection()
        if not selected:
            return

        values = self.budget_list.item(selected[0], "values")
        self.budget_cat.set(values[0])

        self.budget_limit.delete(0, tk.END)
        self.budget_limit.insert(0, values[1].replace("₹", ""))

    def delete_budget(self):
        category = self.budget_cat.get()
        if not category:
            messagebox.showerror("Error", "Select a budget to delete")
            return

        confirm = messagebox.askyesno(
            "Confirm Delete",
            f"Delete budget for '{category}'?"
        )
        if not confirm:
            return

        self.db.delete_budget(category)
        self.load_budgets()

        self.budget_cat.set("")
        self.budget_limit.delete(0, tk.END)

        messagebox.showinfo("Success", "Budget deleted successfully")

    def set_budget(self):
        if not self.budget_cat.get() or not self.budget_limit.get():
            messagebox.showerror("Error", "All fields are required")
            return

        try:
            limit = float(self.budget_limit.get())
            if limit <= 0:
                messagebox.showerror("Error", "Budget limit must be greater than zero")
                return
        except ValueError:
            messagebox.showerror("Error", "Budget limit must be numeric")
            return

        self.db.set_budget(self.budget_cat.get(), limit)
        self.load_budgets()

        self.budget_limit.delete(0, tk.END)
        messagebox.showinfo("Success", "Budget saved / updated successfully")

    def load_budgets(self):
        self.budget_list.delete(*self.budget_list.get_children())
        for c, l in self.db.get_all_budgets():
            self.budget_list.insert("", "end", values=(c, f"₹{l:.2f}"))
