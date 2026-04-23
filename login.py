import tkinter as tk
from tkinter import messagebox
from auth import validate_login, create_user_if_not_exists
from main import FinanceManagerApp

# ---------- COLORS ----------
BG_COLOR = "#eef2f7"
CARD_COLOR = "#ffffff"
SUCCESS = "#16a34a"
TEXT_DARK = "#1f2937"
TEXT_MUTED = "#6b7280"


def launch_login():
    create_user_if_not_exists()

    win = tk.Tk()
    win.title("Personal Finance Manager - Login")
    win.geometry("480x380")
    win.configure(bg=BG_COLOR)
    win.resizable(False, False)

    # ---------- CARD ----------
    card = tk.Frame(win, bg=CARD_COLOR)
    card.place(relx=0.5, rely=0.5, anchor="center", width=360, height=300)

    tk.Label(
        card,
        text="Personal Finance Manager",
        font=("Helvetica", 16, "bold"),
        fg=TEXT_DARK,
        bg=CARD_COLOR
    ).pack(pady=(20, 5))

    tk.Label(
        card,
        text="Secure Login",
        font=("Helvetica", 10),
        fg=TEXT_MUTED,
        bg=CARD_COLOR
    ).pack(pady=(0, 15))

    # ---------- USERNAME ----------
    tk.Label(card, text="Username", bg=CARD_COLOR,
             fg=TEXT_DARK, anchor="w").pack(fill="x", padx=30)

    user = tk.Entry(card, font=("Helvetica", 11),
                    relief="flat", bg="#f1f5f9")
    user.pack(fill="x", padx=30, pady=(0, 12), ipady=6)
    user.focus()

    # ---------- PASSWORD ----------
    tk.Label(card, text="Password", bg=CARD_COLOR,
             fg=TEXT_DARK, anchor="w").pack(fill="x", padx=30)

    pwd_frame = tk.Frame(card, bg=CARD_COLOR)
    pwd_frame.pack(fill="x", padx=30, pady=(0, 20))

    pwd = tk.Entry(
        pwd_frame,
        show="*",
        font=("Helvetica", 11),
        relief="flat",
        bg="#f1f5f9"
    )
    pwd.pack(side="left", fill="x", expand=True, ipady=6)

    show_password = False

    def toggle_password():
        nonlocal show_password
        show_password = not show_password
        pwd.config(show="" if show_password else "*")
        eye_btn.config(text="🙈" if show_password else "👁")

    eye_btn = tk.Button(
        pwd_frame,
        text="👁",
        font=("Helvetica", 10),
        bg="#f1f5f9",
        relief="flat",
        command=toggle_password
    )
    eye_btn.pack(side="right", padx=5)

    # ---------- LOGIN ----------
    def login(event=None):
        success, msg = validate_login(user.get(), pwd.get())
        if success:
            win.destroy()
            root = tk.Tk()
            FinanceManagerApp(root)
            root.mainloop()
        else:
            messagebox.showerror("Login Failed", msg)

    tk.Button(
        card,
        text="Login",
        bg=SUCCESS,
        fg="white",
        font=("Helvetica", 11, "bold"),
        relief="flat",
        command=login
    ).pack(fill="x", padx=30, pady=(0, 10), ipady=8)

    # Press Enter to login
    win.bind("<Return>", login)

    win.mainloop()
