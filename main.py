import customtkinter as ctk
import json
import os
from tkinter import ttk, messagebox
from datetime import datetime

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

app = ctk.CTk()
app.geometry("820x820")
app.title("MoneyTracker")

DATA_FILE = os.path.join(os.path.expanduser("~"), "Documents", "moneytracker_data.json")

try:
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
        transactions = data.get("transactions", [])
        budget = data.get("budget", 0)
except:
    transactions = []
    budget = 0

def save():
    try:
        os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump({
                "transactions": transactions,
                "budget": budget
            }, f, ensure_ascii=False, indent=4)
    except:
        pass

def add_transaction():
    try:
        amount = float(entry_amount.get())
        category = entry_category.get().strip()
        if category == "":
            return

        date = datetime.now().strftime("%d.%m.%Y")

        transactions.append({
            "amount": amount,
            "category": category,
            "date": date
        })

        tag = "even" if len(transactions) % 2 == 0 else "odd"
        tree.insert("", "end", values=(category, f"{amount:.2f}", date), tags=(tag,))

        entry_amount.delete(0, "end")
        entry_category.delete(0, "end")

        update_stats()
        update_history()
        save()
    except:
        pass

def delete_transaction():
    selected = tree.selection()
    if not selected:
        return

    index = tree.index(selected[0])
    tree.delete(selected[0])
    transactions.pop(index)

    update_stats()
    update_history()
    save()

def edit_transaction():
    selected = tree.selection()
    if not selected:
        return

    index = tree.index(selected[0])
    t = transactions[index]

    win = ctk.CTkToplevel(app)
    win.title("Редагувати")
    win.geometry("300x200")

    amount = ctk.CTkEntry(win)
    amount.insert(0, t["amount"])
    amount.pack(pady=5)

    category = ctk.CTkEntry(win)
    category.insert(0, t["category"])
    category.pack(pady=5)

    def save_edit():
        try:
            t["amount"] = float(amount.get())
            t["category"] = category.get()

            tree.item(selected[0], values=(t["category"], f"{t['amount']:.2f}", t["date"]))

            update_stats()
            update_history()
            save()
            win.destroy()
        except:
            pass

    ctk.CTkButton(win, text="Зберегти", command=save_edit).pack(pady=10)

def clear_history():
    confirm = messagebox.askyesno("Підтвердження", "Очистити всю історію і бюджет?")
    if not confirm:
        return

    global transactions, budget
    transactions = []
    budget = 0

    for item in tree.get_children():
        tree.delete(item)

    entry_budget.delete(0, "end")

    update_stats()
    update_history()
    save()

def set_budget():
    global budget
    try:
        budget = float(entry_budget.get())
        update_stats()
        save()
    except:
        pass

def update_stats():
    total = sum(t["amount"] for t in transactions)

    balance_label.configure(text=f"Витрати: {total:.2f} грн")

    if budget > 0:
        top_balance_label.configure(text=f"Актуальний баланс: {budget - total:.2f} грн")
    else:
        top_balance_label.configure(text="Актуальний баланс: 0 грн")

    if budget == 0:
        status_label.configure(text="Встановіть бюджет", text_color="gray")
    elif total > budget:
        status_label.configure(text="❌ Перевищено бюджет", text_color="#ff4d4d")
    elif total > budget * 0.8:
        status_label.configure(text="⚠ Майже ліміт", text_color="#ffaa00")
    else:
        status_label.configure(text="✅ В межах бюджету", text_color="#00cc66")

def update_history():
    history_box.delete("1.0", "end")

    grouped = {}
    for t in transactions:
        grouped.setdefault(t["date"], []).append(t)

    for date, items in grouped.items():
        history_box.insert("end", f"\n📅 {date}\n")
        total = 0
        for i in items:
            history_box.insert("end", f"   {i['category']} — {i['amount']} грн\n")
            total += i["amount"]
        history_box.insert("end", f"   Разом: {total} грн\n")

def on_closing():
    save()
    app.destroy()

app.protocol("WM_DELETE_WINDOW", on_closing)

# UI

top = ctk.CTkFrame(app, fg_color="transparent")
top.pack(fill="x", padx=20, pady=10)

ctk.CTkLabel(top, text="💰 MoneyTracker", font=("Arial", 28)).pack(side="left")

top_balance_label = ctk.CTkLabel(top, text="Актуальний баланс: 0 грн", font=("Arial", 18, "bold"))
top_balance_label.pack(side="right")

budget_frame = ctk.CTkFrame(app)
budget_frame.pack(fill="x", padx=20, pady=10)

ctk.CTkLabel(budget_frame, text="💳 Бюджет", font=("Arial", 18, "bold")).pack()
entry_budget = ctk.CTkEntry(budget_frame, placeholder_text="Введіть бюджет (грн)")
entry_budget.pack(fill="x", padx=10, pady=5)
ctk.CTkButton(budget_frame, text="Зберегти бюджет", command=set_budget).pack(anchor="w", padx=10)

input_frame = ctk.CTkFrame(app)
input_frame.pack(fill="x", padx=20, pady=10)

ctk.CTkLabel(input_frame, text="+ Додати витрату", font=("Arial", 18, "bold")).pack()

entry_amount = ctk.CTkEntry(input_frame, placeholder_text="Сума (грн)")
entry_amount.pack(fill="x", padx=10, pady=5)

entry_category = ctk.CTkEntry(input_frame, placeholder_text="Категорія")
entry_category.pack(fill="x", padx=10, pady=5)

ctk.CTkButton(input_frame, text="+ Додати", command=add_transaction).pack(anchor="w", padx=10)

# -------- ТАБЛИЦА --------
table_frame = ctk.CTkFrame(app)
table_frame.pack(fill="both", expand=True, padx=20, pady=10)

style = ttk.Style()
style.theme_use("default")

style.configure("Treeview",
    background="#2b2b2b",
    foreground="white",
    fieldbackground="#2b2b2b",
    rowheight=30)

style.configure("Treeview.Heading",
    background="#1f1f1f",
    foreground="white",
    font=("Arial", 13, "bold"))

# ❗ ВОТ ЭТО УБИРАЕТ ПОДСВЕТКУ
style.map("Treeview.Heading",
    background=[("active", "#1f1f1f")],
    foreground=[("active", "white")])

tree = ttk.Treeview(table_frame, columns=("Категорія", "Сума", "Дата"), show="headings")
tree.heading("Категорія", text="Категорія")
tree.heading("Сума", text="Сума")
tree.heading("Дата", text="Дата")
tree.pack(fill="both", expand=True)

btn_frame = ctk.CTkFrame(table_frame, fg_color="transparent")
btn_frame.pack(pady=5)

ctk.CTkButton(btn_frame, text="🗑 Видалити обране", command=delete_transaction).pack(side="left", padx=10)
ctk.CTkButton(btn_frame, text="🖊 Редагувати обране", command=edit_transaction).pack(side="left", padx=10)
ctk.CTkButton(btn_frame, text="🧹 Очистити історію", command=clear_history).pack(side="left", padx=10)

# -------- СТАТИСТИКА --------
stats = ctk.CTkFrame(app)
stats.pack(fill="x", padx=20, pady=10)

balance_label = ctk.CTkLabel(stats, text="", font=("Arial", 18, "bold"))
balance_label.pack()

status_label = ctk.CTkLabel(stats, text="")
status_label.pack()

# -------- ІСТОРІЯ --------
history_box = ctk.CTkTextbox(app, height=200)
history_box.pack(fill="x", padx=20, pady=10)

update_stats()
update_history()

app.mainloop()