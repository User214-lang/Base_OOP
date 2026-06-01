from abc import ABC, abstractmethod
from typing import Dict, List, Optional
import uuid

class AbstractAccount(ABC):

    def __init__(self, user_id, data, currency, balance, status):
        self.user_id=user_id
        self.data=data
        self._balance=balance
        self.status=status
        self.currency = currency

    @abstractmethod
    def deposit(self, amount):
        pass

    @abstractmethod
    def withdraw(self, amount):
        pass

    @abstractmethod
    def get_account_info(self):
        pass

class AccountFrozenError(Exception): pass
class AccountClosedError(Exception): pass
class InvalidOperationError(Exception): pass
class InsufficientFundsError(Exception): pass


class BankAccount(AbstractAccount):

    STATUS = ("active", "frozen", "close")
    CURRENCY = ("RUB", "USD", "EUR", "KZT", "CNY")

    def __init__(self, data, balance, currency, status = "active", user_id = None):
        if str(user_id) == "":
            raise InvalidOperationError("Empty id")

        if str(data) =="":
            raise InvalidOperationError("Empty name")

        if balance < 0:
            raise InvalidOperationError("Negative balance")

        if status not in self.STATUS:
            raise InvalidOperationError("Invalid status")
        
        if user_id is None:
            user_id = uuid.uuid4().hex[:8]
        
        InvalidOperationError("Invalid id")
    
        super().__init__(user_id, data, currency, balance, status)


    def deposit(self, amount):
        if self.status == "frozen":
            raise AccountFrozenError("Account frozen")
        if self.status == "close":
            raise AccountClosedError("Account close")
        if amount <0:
            raise InvalidOperationError("Negative balance")
        
        self._balance += amount

    def withdraw(self, amount):
        if self.status == "frozen":
            raise AccountFrozenError("Account frozen")
        if self.status == "close":
            raise AccountClosedError("Account close")
        if amount <=0:
            raise InvalidOperationError("Negative balance")
        if amount > self._balance:
            raise InsufficientFundsError("Not enough money")
        
        self._balance -= amount

    def get_account_info(self):
        return {
            "id": self.user_id,
            "data": self.data,
            "balance": self._balance,
            "status": self.status
        }
    
    def __str__(self):
        last_four_numbers = str(self.user_id)[-4:]
        return (f"Type: BankAccount\n"
        f"Client: {self.data}\n"
        f"four_numbers: {last_four_numbers}\n"
        f"Status: {self.status}\n"
        f"Balance: {self._balance} {self.currency}\n")
    

class SavingsAccount(BankAccount):
    def __init__(self, data, balance, currency, status="active", user_id = None, 
             min_balance=1000, monthly_interest_rate=0.02):
        
        super().__init__(data, balance, currency, status, user_id)
        self._min_balance = min_balance
        self._monthly_interest_rate = monthly_interest_rate

    def withdraw(self, amount):
        
        if self._balance - amount < self._min_balance:
            raise InsufficientFundsError(
                f"Снятие невозможно. Минимальный остаток: {self._min_balance} {self.currency}")
        super().withdraw(amount)

    def apply_monthly_interest(self):
        interest = self._balance * self._monthly_interest_rate
        self._balance += interest
        print(f"Начислено процентов: {interest} {self.currency}")

    def get_account_info(self):
        info = super().get_account_info()

        info["min_balance"] = self._min_balance
        info["monthly_interest_rate"] = self._monthly_interest_rate
        return info
    
    def __str__(self):
        parent_str = super().__str__()
        parent_str = parent_str.replace("BankAccount", "SavingsAccount").rstrip('\n')
        return (parent_str +
            f"\nМинимальный баланс: {self._min_balance} {self.currency}" +
            f"\nСтавка: {self._monthly_interest_rate}\n")
    
class PremiumAccount(BankAccount):
    def __init__(self, data, balance, currency, status="active", user_id=None,
                 overdraft_limit=5000, fee=100, max_transaction_limit=10000):
        super().__init__(data, balance, currency, status, user_id)
        self._overdraft_limit = overdraft_limit
        self._monthly_fee = fee
        self._max_transaction_limit = max_transaction_limit

    def withdraw(self, amount):
        if self.status == "frozen":
            raise AccountFrozenError("Account frozen")
        if self.status == "close":
            raise AccountClosedError("Account close")
        if amount > self._max_transaction_limit:
            raise InvalidOperationError(f"Превышен лимит транзакций: {self._max_transaction_limit}")
        if amount > self._balance + self._overdraft_limit:
            raise InsufficientFundsError(f"Превышен овердрафт {self._balance + self._overdraft_limit}")
        
        self._balance -= amount

    def apply_monthly_fee(self):
        if self._monthly_fee > self._balance + self._overdraft_limit:
            raise InsufficientFundsError(f"Недостаточно средств для списания комиссии {self._monthly_fee}")
        self._balance -= self._monthly_fee
        print(f"Комиссия {self._monthly_fee} {self.currency}")

    def get_account_info(self):
        info = super().get_account_info()
        info["overdraft_limit"] = self._overdraft_limit
        info["monthly_fee"] = self._monthly_fee
        info["max_transaction_limit"] = self._max_transaction_limit
        return info

    def __str__(self):
        last_four = str(self.user_id)[-4:]
        return (f"PremiumAccount\n"
                f"Client: {self.data}\n"
                f"Account: {last_four}\n"
                f"Status: {self.status}\n"
                f"Balance: {self._balance} {self.currency}\n"
                f"Overdraft limit: {self._overdraft_limit} {self.currency}\n"
                f"Monthly fee: {self._monthly_fee} {self.currency}\n"
                f"Max transaction limit: {self._max_transaction_limit} {self.currency}")
    
class InvestmentAccount(BankAccount):
    def __init__(self, data, balance, currency, status="active", user_id=None,
                 portfolio=None):
        super().__init__(data, balance, currency, status, user_id)

        if portfolio is None:
            self._portfolio = {"stocks": 0.4, "bonds": 0.4, "etf": 0.2}
        else:
            self._portfolio = portfolio 

        self._expected_returns = {
            "stocks": 0.09,
            "bonds": 0.04,
            "etf": 0.05
        }

    def withdraw(self, amount):
        if self.status == "frozen":
            raise AccountFrozenError("Account frozen")
        if self.status == "close":
            raise AccountClosedError("Account closed")
        if not isinstance(amount, (int, float)) or amount <= 0:
            raise InvalidOperationError("Amount must be positive")
        if amount > self._balance:
            raise InsufficientFundsError(
                f"Недостаточно средств. {self._balance} {self.currency}"
            )
        self._balance -= amount

    def project_yearly_growth(self):
        total_growth = 0.0
        for asset, weight in self._portfolio.items():
            invested = self._balance * weight
            growth = invested * self._expected_returns.get(asset, 0.0)
            total_growth += growth
        return total_growth

    def get_account_info(self):
        info = super().get_account_info()
        info["portfolio"] = self._portfolio.copy()
        info["expected_yearly_growth"] = self.project_yearly_growth()
        return info

    def __str__(self):
        last_four = str(self.user_id)[-4:]
        return (f"InvestmentAccount\n"
                f"Client: {self.data}\n"
                f"Account: ...{last_four}\n"
                f"Status: {self.status}\n"
                f"Balance: {self._balance} {self.currency}\n"
                f"Portfolio: {self._portfolio}\n"
                f"Projected yearly growth: {self.project_yearly_growth()} {self.currency}")

"""
class Client:
    def __init__(self,
        full_name: str,
        age: int,
        phone: str = "",
        email: str = "",
        status: str = "active",
        user_id: Optional[str] = None
    ):
        if age < 18:
            raise ValueError("Возраст меньше 18")
        if status not in "active":
            raise ValueError("Cxtn заморожен или закрыт")
        
        self._full_name = full_name
        self._age = age
        self._phone = phone
        self._email = email
        self._status = status
        self._user_ids: List[str] = []


class Bank:
    def __init__(self):
        self._clients = {}

    def add_client(self):
        self._clients[self._clients.user_id] = _lient

    def open_account(self):
"""