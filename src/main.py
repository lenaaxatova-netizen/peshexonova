
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
from decimal import Decimal, InvalidOperation

import database
import finance

database.init_db()

root = tk.Tk()
root.title("Personal Finance — Личные финансы")
root.geometry("1050x650")
root.configure(bg="#f0f4f8")

selected_id = None


def money(value):
    return f"{Decimal(value) / 100:,.2f} руб."


def refresh():
    for item in table.get_children():
        table.delete(item)

    transactions = database.get_transactions()

    for row in transactions:
        table.insert("", "end", iid=str(row[0]), values=(
            row[1], money(row[2]), row[3], row[4], row[5]
        ))

    income, expenses, balance = finance.calculate_summary(
        transactions
    )

    income_label.config(text=f"Доходы: {money(income)}")
    expense_label.config(text=f"Расходы: {money(expenses)}")
    balance_label.config(text=f"Баланс: {money(balance)}")


def clear():
    global selected_id
    selected_id = None
    amount_var.set("")
    category_var.set("")
    description_var.set("")
    date_var.set(date.today().isoformat())


def save():
    try:
        amount = Decimal(amount_var.get().replace(",", "."))

        if not amount.is_finite() or amount <= 0:
            raise ValueError()

        if amount != amount.quantize(Decimal("0.01")):
            raise ValueError()

        amount = int(amount * 100)
        date.fromisoformat(date_var.get())

        category = category_var.get().strip()
        if not category:
            raise ValueError()

        values = (
            type_var.get(),
            amount,
            category,
            date_var.get(),
            description_var.get()
        )

        if selected_id is None:
            database.add_transaction(*values)
        else:
            database.update_transaction(selected_id, *values)

        clear()
        refresh()

    except (ValueError, InvalidOperation):
        messagebox.showerror(
            "Ошибка",
            "Проверьте сумму, категорию и дату операции."
        )


def edit():
    global selected_id
    selection = table.selection()

    if not selection:
        messagebox.showwarning("Внимание", "Выберите операцию.")
        return

    selected_id = int(selection[0])

    for row in database.get_transactions():
        if row[0] == selected_id:
            type_var.set(row[1])
            amount_var.set(str(Decimal(row[2]) / 100))
            category_var.set(row[3])
            date_var.set(row[4])
            description_var.set(row[5] or "")
            break


def delete():
    selection = table.selection()

    if not selection:
        messagebox.showwarning("Внимание", "Выберите операцию.")
        return

    if messagebox.askyesno("Удаление", "Удалить операцию?"):
        database.delete_transaction(int(selection[0]))
        clear()
        refresh()


def report():
    transactions = database.get_transactions()
    categories = finance.expenses_by_category(transactions)

    text = "\n".join(
        f"{category}: {money(amount)}"
        for category, amount in sorted(categories.items())
    )

    messagebox.showinfo(
        "Анализ расходов",
        text or "Расходы отсутствуют."
    )


tk.Label(
    root,
    text="Personal Finance",
    font=("Arial", 24, "bold"),
    bg="#f0f4f8",
    fg="#203864"
).pack(pady=15)

summary = tk.Frame(root, bg="#f0f4f8")
summary.pack(pady=10)

income_label = tk.Label(
    summary, fg="green", font=("Arial", 13), bg="#f0f4f8"
)
income_label.pack(side="left", padx=20)

expense_label = tk.Label(
    summary, fg="red", font=("Arial", 13), bg="#f0f4f8"
)
expense_label.pack(side="left", padx=20)

balance_label = tk.Label(
    summary, fg="#203864", font=("Arial", 13, "bold"),
    bg="#f0f4f8"
)
balance_label.pack(side="left", padx=20)

form = ttk.LabelFrame(root, text="Финансовая операция")
form.pack(fill="x", padx=20, pady=10)

type_var = tk.StringVar(value="Расход")
amount_var = tk.StringVar()
category_var = tk.StringVar()
date_var = tk.StringVar(value=date.today().isoformat())
description_var = tk.StringVar()

fields = [
    ("Тип", type_var),
    ("Сумма", amount_var),
    ("Категория", category_var),
    ("Дата (ГГГГ-ММ-ДД)", date_var),
    ("Описание", description_var)
]

for i, (label, variable) in enumerate(fields):
    ttk.Label(form, text=label).grid(
        row=0, column=i, padx=8, pady=5
    )

    if i == 0:
        widget = ttk.Combobox(
            form, textvariable=variable,
            values=["Доход", "Расход"],
            state="readonly", width=15
        )
    else:
        widget = ttk.Entry(
            form, textvariable=variable, width=20
        )

    widget.grid(row=1, column=i, padx=8, pady=8)

buttons = ttk.Frame(root)
buttons.pack(pady=10)

ttk.Button(
    buttons, text="Сохранить", command=save
).pack(side="left", padx=5)

ttk.Button(
    buttons, text="Редактировать", command=edit
).pack(side="left", padx=5)

ttk.Button(
    buttons, text="Удалить", command=delete
).pack(side="left", padx=5)

ttk.Button(
    buttons, text="Очистить", command=clear
).pack(side="left", padx=5)

ttk.Button(
    buttons, text="Анализ расходов", command=report
).pack(side="left", padx=5)

columns = ("type", "amount", "category", "date", "description")

table = ttk.Treeview(
    root, columns=columns, show="headings"
)

headings = [
    "Тип", "Сумма", "Категория", "Дата", "Описание"
]

for column, heading in zip(columns, headings):
    table.heading(column, text=heading)
    table.column(column, width=150, anchor="center")

table.pack(fill="both", expand=True, padx=20, pady=15)

refresh()
root.mainloop()
