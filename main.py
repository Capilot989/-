import csv
import json
import os
from ru_local import *


def read_csv_file(filename: str) -> list:
    """
    Read data from a CSV file and convert it to a list of dictionaries.

    Args:
        filename (str): Path to the CSV file to read

    Returns:
        list: List of dictionaries where keys are column headers and values
              are row data
    """
    with open(filename, 'r', encoding='utf-8') as file:
        csv_reader = csv.reader(file)
        headers = next(csv_reader)
        data = []

        for row in csv_reader:
            row_dict = {}
            for i, header in enumerate(headers):
                clean_header = header.strip()
                clean_value = row[i].strip()
                row_dict[clean_header] = clean_value
            data.append(row_dict)

    return data


def read_json_file(filename: str) -> list:
    """
    Read data from a JSON file and parse it as a list.

    Args:
        filename (str): Path to the JSON file to read

    Returns:
        list: Parsed JSON data as a Python list

    Raises:
        FileNotFoundError: If the specified file doesn't exist
        json.JSONDecodeError: If the file contains invalid JSON
    """
    with open(filename, 'r', encoding='utf-8') as file:
        data = json.load(file)
    return data


def import_financial_data(filename: str) -> list:
    """
    Import financial data from either CSV or JSON file based on file extension.

    Args:
        filename (str): Path to the financial data file (CSV or JSON)

    Returns:
        list: Financial data as a list of transactions
    """
    ext = os.path.splitext(filename)[1].lower()

    if ext == '.csv':
        return read_csv_file(filename)
    elif ext == '.json':
        return read_json_file(filename)
    else:
        raise ValueError(f'Unsupported file type {ext}. Use .csv or .json')




#2
def create_categories() -> dict:
    """
        Create a dictionary of transaction categories with their associated keywords.

        Returns:
            dict: Dictionary where keys are category names and values are lists
                  of keywords associated with each category.
        """
    categories = {
        "Супермаркеты": [
            "пятерочка", "магнит", "перекресток",
            "лента", "ашан", "метро", "окей", "дикси",
            "вкусВилл", "билла", "быстроном", "ярче"
        ],

        "Фастфуд": [
            "вкусно и точка", "rostic's", "теремок",
            "академия кофе", "бургер кинг", "хан буз",
            "свиток"
        ],

        "Ресторан": [
            "якитория", "чайхона", "шоколадница",
            "кофемания"
        ],

        "Такси": [
            "яндекс.такси", "такси maxim", "uber"
        ],

        "Каршеринг": [
            "каршеринг", "ситимобил"
        ],

        "Общественный транспорт": [
          "метро", "аэроэкспресс", "ппк", "мцд"
        ],

        "ЖКХ": [
            "новосибэнергосбыт", "моэк", "ростелеком", "мгтс",
            "дом.ru", "новосибводоканал"
        ],

        "Связь": [
            "мтс", "tele2", "мегафон", "билайн"
        ],

        "Онлайн кинотеатры": [
            "ivi", "oko", "kinopub"
        ],

        "Онлайн-сервисы": [
            "яндекс.плюс", "vk", "steam",
            "youtube premium", "apple music", "spotify"
        ],

        "Маркетплейсы": [
            "ozon", "wildberries", "яндекс.маркет"
        ],

        "Развлечения": [
            "кинотеатр", "арена", "цирк", "парк", "зоопарк"
        ],

        "Магазины электроники": [
            "м.видео", "эльдорадо", "связной", "евросеть",
            "dns"
        ],

        "Зарплата": [
            "зарплата"
        ],

        "Переводы": [
            "перевод"
        ]
    }
    return categories

def categorize_transaction(description: str, categories: dict) -> str:
    """
        Categorize a transaction based on its description.

        Args:
            description (str): Transaction description text
            categories (dict): Dictionary of categories and their keywords

        Returns:
            str: Category name if a match is found, otherwise "Other"
        """
    lower_descr = description.lower()
    for category, key_words in categories.items():
        if any(key_word in lower_descr for key_word in key_words):
            return category
    return "Другое"

def categorize_all_transactions(transactions: list) -> list:
    """
       Categorize all transactions in the provided list.

       Args:
           transactions (list): List of transaction dictionaries

       Returns:
           list: List of transactions with added 'Category' field
       """
    all_categories = create_categories()
    update_transactions = []

    for transaction in transactions:
        description = transaction['Описание']
        category = categorize_transaction(description, all_categories)
        transaction['Категория'] = category
        update_transactions.append(transaction)

    return update_transactions
#print(categorize_all_transactions(import_financial_data('detailed_bank_statement.csv')))

from collections import defaultdict
from datetime import datetime


def calculate_basic_stats(transactions: list) -> dict:
    total_income = sum(float(transaction['Сумма'])
                       for transaction in transactions if float(transaction['Сумма']) > 0)
    total_expense = sum(float(transaction['Сумма'])
                        for transaction in transactions if float(transaction['Сумма']) < 0)
    balance = total_income + total_expense
    transaction_count = len(transactions)

    return {
        'total_income': total_income,
        'total_expense': total_expense,
        'balance': balance,
        'transaction_count': transaction_count
    }


def calculate_by_category(transactions: list) -> dict:
    category_stats = defaultdict(
        lambda: {'sum': 0, 'count': 0, 'expense_percent': 0, 'income_percent': 0})

    total_expense = sum(float(transaction['Сумма'])
                        for transaction in transactions if float(transaction['Сумма']) < 0)
    total_income = sum(float(transaction['Сумма'])
                       for transaction in transactions if float(transaction['Сумма']) > 0)

    for transaction in transactions:
        category = transaction['Категория']
        amount = float(transaction['Сумма'])

        category_stats[category]['sum'] += amount
        category_stats[category]['count'] += 1

    for category, data in category_stats.items():
        if data['sum'] < 0:
            data['expense_percent'] = (
                    abs(data['sum']) / abs(total_expense) * 100) if total_expense != 0 else 0
            data['income_percent'] = 0

        else:
            data['income_percent'] = (
                    data['sum'] / total_income * 100) if total_income != 0 else 0
            data['expense_percent'] = 0

    return dict(category_stats)

def analyze_by_time(transactions: list) -> dict:
    monthly_stats = defaultdict(lambda: {'income': 0, 'expenses': 0})

    for transaction in transactions:
        date_obj = datetime.strptime(transaction['Дата'], '%d.%m.%Y')
        month_str = date_obj.strftime('%Y-%m')
        if float(transaction['Сумма']) > 0:
            monthly_stats[month_str]['income'] += float(transaction['Сумма'])
        else:
            monthly_stats[month_str]['expenses'] += abs(float(transaction['Сумма']))

    return dict(monthly_stats)
print(analyze_by_time(categorize_all_transactions(import_financial_data('detailed_bank_statement.csv'))))
print(calculate_by_category(categorize_all_transactions(import_financial_data('detailed_bank_statement.csv'))))
# print(calculate_basic_stats(categorize_all_transactions(import_financial_data('detailed_bank_statement.csv'))))


from ru_local import *
from datetime import datetime


def analyze_historical_spending(transactions: list) -> dict:
    """
    Analyzes historical spending data by categories.
    Args:
        transactions (list): List of transactions in unified format
    Returns:
        Dictionary with spending analysis by categories
    """
    category_data = {}
    months = set()

    for transaction in transactions:

        amount = float(transaction['Сумма'])

        if amount < 0:
            category = transaction['Категория']
            amount_abs = abs(amount)

            date_obj = datetime.strptime(transaction['Дата'], DATE_FORMAT)
            month = date_obj.strftime(MONTH_FORMAT)
            months.add(month)

            if category not in category_data:
                category_data[category] = {
                    'total': 0,
                    'count': 0,
                    'max': 0
                }

            category_data[category]['total'] += amount_abs
            category_data[category]['count'] += 1

            if amount_abs > category_data[category]['max']:
                category_data[category]['max'] = amount_abs

    result = {}
    num_months = len(months) if months else 1

    for category, data in category_data.items():
        avg_monthly = data['total'] / num_months
        result[category] = {
            'avg_monthly': round(avg_monthly, 2),
            'max': data['max'],
            'count': data['count'],
            'total_months': num_months
        }

    return result


def create_budget_template(analysis: dict, transactions: list) -> dict:
    """
    Creates budget template based on spending analysis.
    Args:
        analysis (dict): Result from analyze_historical_spending
        transactions (list): Transactions for income calculation
    Returns:
        Dictionary with budget limits by categories
    """
    budget = {}

    monthly_income = calculate_monthly_income(transactions)

    for category, data in analysis.items():
        avg_spending = data['avg_monthly']

        if avg_spending > 3000:
            budget[category] = round(avg_spending * 0.85)
        else:
            budget[category] = round(avg_spending * 0.95)

    budget[SAVINGS] = round(monthly_income * 0.1)
    return budget


def calculate_monthly_income(transactions: list) -> float:
    """
    Calculates average monthly income from transactions.
    Args:
        transactions (list): List of transactions
    Returns:
        Average monthly income as float
    """
    monthly_totals = {}

    for transaction in transactions:
        amount = float(transaction['Сумма'])

        if amount > 0:
            date_obj = datetime.strptime(transaction['Дата'], DATE_FORMAT)
            month = date_obj.strftime(MONTH_FORMAT)

            if month not in monthly_totals:
                monthly_totals[month] = 0
            monthly_totals[month] += amount

    if monthly_totals:
        return sum(monthly_totals.values()) / len(monthly_totals)
    else:
        return 0


def compare_budget_vs_actual(budget: dict, transactions: list, target_month: str = None) -> dict:
    """
    Compares budget with actual spending.
    Args:
        budget (dict): Budget from create_budget_template
        transactions (list): Actual transactions to compare
        target_month (str): Specific month to analyze (optional)
    Returns:
        Dictionary with budget comparison results
    """
    actual_spending = {}

    for transaction in transactions:
        amount = float(transaction['Сумма'])

        if amount < 0:
            if target_month:
                date_obj = datetime.strptime(transaction['Дата'], DATE_FORMAT)
                transaction_month = date_obj.strftime(MONTH_FORMAT)
                if transaction_month != target_month:
                    continue

            category = transaction['Категория']
            amount_abs = abs(amount)

            if category not in actual_spending:
                actual_spending[category] = 0
            actual_spending[category] += amount_abs

    comparison = {}
    for category, planned_amount in budget.items():

        if category == SAVINGS:
            continue

        actual_amount = actual_spending.get(category, 0)

        if actual_amount <= planned_amount:
            status = IN_BUDGET
        else:
            status = OVER_BUDGET

        comparison[category] = {
            PLANNED: planned_amount,
            ACTUAL: round(actual_amount, 2),
            STATUS: status,
            PERCENT_OVER: 0 if planned_amount <= 0 else round(
                ((actual_amount - planned_amount) / planned_amount * 100), 1)
        }

    return comparison
transaction = categorize_all_transactions(import_financial_data('detailed_bank_statement.csv'))
analysis = analyze_historical_spending(transaction)
budget = create_budget_template(analysis, transaction)
print(analyze_historical_spending(transaction))
print(create_budget_template(analysis, transaction))
print(calculate_monthly_income(transaction))
print(compare_budget_vs_actual(budget, transaction))
