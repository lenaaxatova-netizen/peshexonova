
def calculate_summary(transactions):
    income = sum(
        row[2] for row in transactions if row[1] == "Доход"
    )
    expenses = sum(
        row[2] for row in transactions if row[1] == "Расход"
    )
    return income, expenses, income - expenses


def expenses_by_category(transactions):
    result = {}
    for row in transactions:
        if row[1] == "Расход":
            category = row[3]
            result[category] = result.get(category, 0) + row[2]
    return result
