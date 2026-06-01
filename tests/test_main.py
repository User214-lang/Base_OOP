import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))
from main import BankAccount, AccountFrozenError, InvalidOperationError, InsufficientFundsError, InvestmentAccount
from main import SavingsAccount, PremiumAccount

def main():

    # Активный счет
    active_account = BankAccount(
        data ="Иван Иванов",
        balance=1000,
        status="active",
        currency="RUB"
    )
    print(active_account)
    print()

    # Замороженный счет
    frozen_account= BankAccount(
        data ="Иван Иванов",
        balance=1000,
        status="frozen",
        currency="USD"
    )
    print(frozen_account)
    print()

    # Сберегательный счет
    saving_account = SavingsAccount(
        data="Иман Иванов",
        balance=5000,
        status="active",
        currency="RUB",
        min_balance=1000,
        monthly_interest_rate=0.02
    )

    # Попытка операций над замороженным счетом
    try:
        frozen_account.deposit(100)
        print(f"Пополнение {frozen_account._balance} RUB")
        frozen_account.withdraw(200)
        print(f"Снятие {frozen_account._balance} RUB")
    except Exception as e:
        print(f"Ошибка: {e}")
    print()

    # Валидное пополнение и снятие для сберегательного счета
    amount_dep = 100
    currency = saving_account.currency
    try:
        saving_account.deposit(amount_dep)
        print(f"Пополнение на {amount_dep} {currency}")
        print(f"Текущий баланс: {saving_account._balance} {currency}\n")
    except Exception as e:
        print(f"Ошибка: {e}")

    amount_wd = 200
    try:
        saving_account.withdraw(amount_wd)
        print(f"Списание на {amount_wd} {currency}")
        print(f"Текущий баланс: {saving_account._balance} {currency}\n")
    except Exception as e:
        print(f"Ошибка: {e}")

    # Операции над сберегательным счетом
    print("Валидное пополнение на сберегательном счете")
    try:
        print(saving_account)
        print()
        saving_account.deposit(2000)
        print(f"Пополнение на {amount_dep} {currency}")
        print(f"Текущий баланс: {saving_account._balance} {currency}\n")
        print()
    except InsufficientFundsError as e:
        print(f"Ошибка (ожидаемо): {e}")
        print()

    print("Валидное списание на сберегательном счете")
    try:
        saving_account.withdraw(1000)
        print(f"Списание на {amount_wd} {currency}")
        print(f"Текущий баланс: {saving_account._balance} {currency}\n")
    except InsufficientFundsError as e:
        print(f"Ошибка (ожидаемо): {e}")
        print()

    print("Списание с остатком < min_balance")
    try:
        saving_account.withdraw(5500)
        print("Не должно появится!!")
    except InsufficientFundsError as e:
        print(f"Ошибка (ожидаемо): {e}")
        print()

    print("Начисление процентов")
    try:
        acc2 = SavingsAccount("Иван Иванов", 10000, "RUB", min_balance=1000, monthly_interest_rate=0.2)
        print(acc2)
        acc2.apply_monthly_interest()
        print(f"Баланс после процентов: {acc2._balance} {acc2.currency}")
        print()
        print(acc2.get_account_info())
    except Exception as e:
        print(f"Ошибка: {e}")

    # Операции над премиум-счетом
    print("Создание премиум счета")
    premium_account = PremiumAccount(
        data="123",
        balance=5000,
        currency="USD",
        status="active",
        overdraft_limit=2000,
        fee=150,
        max_transaction_limit=3000
    )
    print(premium_account)
    print()

    print("Пополнение премиум счета")
    try:
        premium_account.deposit(1000)
        print(f"Пополнение на {amount_dep} {premium_account.currency}")
        print(f"Текущий баланс: {premium_account._balance} {premium_account.currency}\n")
    except Exception as e:
        print(f"  Ошибка: {e}\n")

    print("Снятие при доступном балансе")
    try:
        premium_account.withdraw(2000)
        print(f"Списание на {2000} {premium_account.currency}")
        print(f"Текущий баланс: {premium_account._balance} {premium_account.currency}\n")
    except Exception as e:
        print(f"  Ошибка: {e}\n")

    print("Снятие с овердрафтом")
    try:
        premium_account.withdraw(5000)
        print(f"  Баланс после снятия: {premium_account._balance} {premium_account.currency}\n")
    except Exception as e:
        print(f"  Ошибка: {e}\n")

    print("Попытка снятия больше овердрафта")
    try:
        premium_account.withdraw(2000)
        print(f"  Баланс: {premium_account._balance} {premium_account.currency}")
    except InsufficientFundsError as e:
        print(f"  Ожидаемая ошибка: {e}\n")

    print("Попытка превысить лимит")
    try:
        premium_account.withdraw(100000)
    except InvalidOperationError as e:
        print(f"  Ожидаемая ошибка: {e}\n")

    print("Списание комиссии")
    try:
        premium_account.apply_monthly_fee()
        print(f"  Баланс после комиссии: {premium_account._balance} {premium_account.currency}\n")
    except Exception as e:
        print(f"  Ошибка: {e}\n")

    print("Снятие комиссии если нет средств")
    premium_cm = PremiumAccount(data="комиссия", balance=0, currency="RUB", overdraft_limit=1000, fee=1500)
    try:
        premium_cm.apply_monthly_fee()
    except InsufficientFundsError as e:
        print(f"  Ожидаемая ошибка: {e}\n")

#Тестирование инвестиционного портфеля
    print("Создание инвестиционного счёта")
    inv_account = InvestmentAccount(
        data="123",
        balance=10000,
        currency="USD",
        status="active"
    )
    print(inv_account)
    print()

    print("Создание счёта с портфелем")
    inv_custom = InvestmentAccount(
        data="123",
        balance=20000,
        currency="EUR",
        status="active",
        portfolio={"stocks": 0.6, "bonds": 0.2, "etf": 0.2}
    )
    print(inv_custom)
    print()

    print("Ожидаемый годовой рост")
    growth_default = inv_account.project_yearly_growth()
    print(f"   Прогнозируемый рост: {growth_default} {inv_account.currency}")
    print()

    print("Пополнение")
    inv_account.deposit(2000)
    print(f"Баланс: {inv_account._balance} {inv_account.currency}")
    print()

    print("Снятие")
    inv_account.withdraw(1500)
    print(f"   Баланс: {inv_account._balance} {inv_account.currency}")
    print()

    print("Снятие суммы больше чем на балансе")
    try:
        inv_account.withdraw(20000)
    except InsufficientFundsError as e:
        print(f"   Ожидаемая ошибка: {e}")
    print()

    print("get_account_info():")
    info = inv_custom.get_account_info()
    for key, value in info.items():
        print(f"   {key}: {value}")
    print()

    print("Счет после всех операций")
    print(inv_account)
    print()

    print("project_value_growth")
    print(f"Баланс: {inv_account._balance} {inv_account.currency}")
    print(f"Ожидаемый  рост: {inv_account.project_yearly_growth()} {inv_account.currency}")
    print()

if __name__ == "__main__":
    main()
