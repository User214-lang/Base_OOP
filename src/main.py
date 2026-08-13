from abc import ABC, abstractmethod
from typing import Dict, List, Optional
import uuid
from datetime import datetime
from datetime import timedelta
import time
import json
import csv
import os
import matplotlib.pyplot as plt
from collections import Counter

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

    STATUS = ("active", "frozen", "closed")
    CURRENCY = ("RUB", "USD", "EUR", "KZT", "CNY")

    def __init__(self, data, balance, currency, status = "active", user_id = None):
        if user_id is None:
            user_id = uuid.uuid4().hex[:8]

        elif str(user_id).strip() == "":
            raise InvalidOperationError("ID can't be empty")
        
        if not isinstance(currency, str) or currency.upper() not in self.CURRENCY:
            raise InvalidOperationError("Недопустимая валюта")

        if not data or not str(data).strip():
            raise InvalidOperationError("Empty name")

        if not isinstance(balance, (int, float)) or balance < 0:
            raise InvalidOperationError("Negative balance")

        if status not in self.STATUS:
            raise InvalidOperationError("Invalid status")
    
        super().__init__(user_id, data, currency, balance, status)


    def deposit(self, amount):
        if self.status == "frozen":
            raise AccountFrozenError("Account frozen")
        if self.status == "closed":
            raise AccountClosedError("Account closed")
        if not isinstance(amount, (int, float)) or amount <= 0:
            raise InvalidOperationError("Negative balance or TypeError")
        
        self._balance += amount

    def withdraw(self, amount):
        if self.status == "frozen":
            raise AccountFrozenError("Account frozen")
        if self.status == "closed":
            raise AccountClosedError("Account closed")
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
        if not isinstance(amount, (int, float)) or amount <= 0:
            raise InvalidOperationError("Сумма снятия <=0")
        if self.status == "frozen":
            raise AccountFrozenError("Account frozen")
        if self.status == "closed":
            raise AccountClosedError("Account closed")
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
        if self.status == "closed":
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


class Client:
    def __init__(self,
        full_name: str,
        age: int,
        password: str,
        phone: str = "",
        email: str = "",
        status: str = "active",
        user_id: Optional[str] = None, #// id
        account_ids: Optional[List[str]] = None
    ):
        if age < 18:
            raise ValueError("Возраст меньше 18")
        if status != "active":
            raise ValueError("Счет заморожен или закрыт")
        if not password or not str(password).strip():
            raise ValueError("Пароль не может быть пустым")
        
        self._full_name = full_name
        self._age = age
        self._password = password
        self._phone = phone
        self._email = email
        self._status = status
        self._user_id: str = user_id
        self._account_ids = account_ids or []

    def add_account_id(self, account_id: str):
        self._account_ids.append(account_id)


class Bank:
    def __init__(self, name: str):
        self.name = name
        self._clients: Dict[str, 'Client'] = {}
        self._accounts: Dict[str, 'AbstractAccount'] = {}
        self._attempts: Dict[str, int] = {}
        self._blocked_users: set = set()
        self._suspicious_users: List[Dict] = []

    def add_client(self, client: 'Client'):
        if client._user_id in self._clients:
            raise InvalidOperationError("Клиент с данным id уже существует")
        self._clients[client._user_id] = client
        self._attempts[client._user_id] = 0
        return client._user_id
    
    def get_client(self, user_id: str):
        if user_id not in self._clients:
            raise ValueError("Клиент с данным id не найден")
        return self._clients[user_id]
    
    def open_account(self, user_id: str, account: AbstractAccount):
        client = self.get_client(user_id)

        if account.user_id in self._accounts:
            raise InvalidOperationError("Счёт уже существует")
        
        self._accounts[account.user_id] = account
        if hasattr(client, 'add_account_id'):
            client.add_account_id(account.user_id)
        return account.user_id

    def close_account(self, account_id: str, user_id: str):
        if user_id not in self._clients:
            raise ValueError("Клиент не найден")
        
        client = self._clients[user_id]
        if account_id not in self._accounts:
            raise ValueError(f"Счёт {account_id} не найден")
        
        if account_id not in client._account_ids:
            raise InvalidOperationError(f"Клиент {user_id} не владеет счётом {account_id}")
        
        self._accounts[account_id].status = "closed"



    def _check_owner(self, account_id: str, user_id: str):
        if user_id not in self._clients:
            raise ValueError("Клиент не найден")
        if account_id not in self._accounts:
            raise ValueError(f"Счёт {account_id} не найден")
        if account_id not in self._clients[user_id]._account_ids:
            raise InvalidOperationError(f"Клиент {user_id} не владеет счётом {account_id}")
        return self._accounts[account_id]
    
    def _log_suspicious(self, user_id: str, action: str):
        self._suspicious_users.append({
            "user_id": user_id,
            "action": action,
            "timestamp": datetime.now().isoformat()
        })

    def _is_night_time(self):
        return 0 <= datetime.now().hour < 5

    def freeze_account(self, account_id: str, user_id: str):
        account = self._check_owner(account_id, user_id)
        account.status = "frozen"
        self._log_suspicious(user_id, f"freeze account {account_id}")

        if self._is_night_time():
            raise InvalidOperationError("Операции запрещены с 00:00 до 05:00")

    def unfreeze_account(self, account_id: str, user_id: str):
        account = self._check_owner(account_id, user_id)
        account.status = "active"

    def search_accounts(self, **filters):
        results = []
        for account in self._accounts.values():
            if "status" in filters and account.status != filters["status"]:
                continue
            if "currency" in filters and account.currency != filters["currency"]:
                continue
            if "min_balance" in filters and account._balance < filters["min_balance"]:
                continue
            if "max_balance" in filters and account._balance > filters["max_balance"]:
                continue
            results.append(account)
 
        return results

    def authenticate_client(self, user_id: str, password: str):
        if user_id in self._blocked_users:
            raise InvalidOperationError("Аккаунт заблокирован")
        if user_id not in self._clients:
            raise ValueError("Клиент не найден.")
        client = self._clients[user_id]

        if password != client._password:
            self._attempts[user_id] = self._attempts.get(user_id, 0) + 1

            if self._attempts[user_id] >= 3:
                self._blocked_users.add(user_id)
                raise InvalidOperationError("3 неверные пароля, аккаунт заблокирован")

            remain = 3 - self._attempts[user_id]
            raise ValueError(f"Неверный пароль. Осталось попыток: {remain}.")

        self._attempts[user_id] = 0
        return True
    
    def get_total_balance(self, user_id: Optional[str] = None):
        
        if user_id is None:
            return sum(acc._balance for acc in self._accounts.values())
            
        client = self._clients[user_id]
        total = 0.0
        for acc_id in client._account_ids:
            if acc_id in self._accounts:
                total += self._accounts[acc_id]._balance
        return total
    
    def get_clients_ranking(self, top_n: int = 10):
        
        ranking = []
        for client in self._clients.values():
            client_total = 0.0
            
            for acc_id in client._account_ids:
                if acc_id in self._accounts:
                    client_total += self._accounts[acc_id]._balance
            
            ranking.append({
                "user_id": client._user_id,
                "name": client._full_name,
                "total_balance": client_total,
                "accounts_count": len(client._account_ids)
            })
        
        ranking.sort(key=lambda x: x["total_balance"], reverse=True)
        return ranking[:top_n]

class Transaction:
    def __init__(self,
                 tx_type: str,
                 amount: float,
                 currency: str,
                 sender: Optional[str] = None,
                 receiver: Optional[str] = None,
                 is_external: bool = False,
                 commission: float = 0.0):
        
        self.id = uuid.uuid4().hex[:8]
        self.type = tx_type
        self.amount = amount
        self.currency = currency
        self.commission = commission
        self.sender = sender
        self.receiver = receiver
        self.status = "pending"
        self.reason = ""
        self.created_at = datetime.now()
        self.updated_at = datetime.now()
        self.is_external = is_external

class TransactionQueue:
    def __init__(self):
        self._pending = []
        self._history = []

    def add(self, transaction, priority: int = 0, delay_seconds: int = 0):
        scheduled_time = datetime.now() + timedelta(seconds=delay_seconds)
        self._pending.append({
            "priority": priority,
            "scheduled": scheduled_time,
            "tx": transaction
        })

    def get_ready(self):
        now = datetime.now()
        ready_items = []
        still_waiting = []

        for item in self._pending:
            if item["tx"].status == "pending" and item["scheduled"] <= now:
                ready_items.append(item)
            else:
                still_waiting.append(item)

        self._pending = still_waiting
        ready_items.sort(key=lambda x: x["priority"], reverse=True)
        return [item["tx"] for item in ready_items]

    def cancel(self, transaction_id: str):
        for item in self._pending:
            tx = item["tx"]
            if tx.id == transaction_id and tx.status == "pending":
                tx.status = "cancelled"
                tx.reason = "Отменена пользователем"
                tx.updated_at = datetime.now()
                return True
        return False

class TransactionProcessor:
    
    def __init__(self, bank, audit=None, exchange_rates=None, max_retries=3, retry_delay=1.0):
        self.bank = bank
        self.audit = audit
        self.exchange_rates = exchange_rates or {}
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        self.error_log = []

    def process(self, transaction):
        transaction.commission = self._calc_commission(transaction)

        acc_from = self.bank._accounts.get(transaction.sender)
        acc_to = self.bank._accounts.get(transaction.receiver)

        sender_currency = acc_from.currency if acc_from else transaction.currency
        receiver_currency = acc_to.currency if acc_to else transaction.currency

        if sender_currency != receiver_currency:
            self._convert(transaction, sender_currency, receiver_currency)

        if self.audit:
            flags = self.audit.check_transaction(transaction)
            risk = self.audit.calculate_risk_level(flags)

            if risk == "высокий":
                self.audit.record("SECURITY", "Операция заблокирована: высокий риск", transaction.sender)
                transaction.status = "failed"
                transaction.reason = "Операция отклонена"
                transaction.updated_at = datetime.now()
                return False

            if risk != "низкий":
                self.audit.record("WARNING", f"Подозрение: {', '.join(flags)}", transaction.sender)

        success = self._execute_with_retries(transaction)

        transaction.status = "completed" if success else "failed"
        
        if not success and not transaction.reason:
            transaction.reason = "Превышено количество попыток выполнения"

        transaction.updated_at = datetime.now()
        return success

    def _execute_with_retries(self, tx):
        for attempt in range(1, self.max_retries + 1):
            try:
                if self._run_bank_logic(tx):
                    return True
            except (ValueError, AccountFrozenError, AccountClosedError,
                    InvalidOperationError, InsufficientFundsError) as e:
                tx.reason = str(e)
                self._log_error(tx, str(e))
                return False
            except Exception as e:
                self._log_error(tx, f"Попытка {attempt} failed: {e}")
                if attempt < self.max_retries:
                    time.sleep(self.retry_delay)
                else:
                    tx.reason = "Технический сбой после повторов"
                    return False
        return False
    
    def _calc_commission(self, tx):
        if tx.type == "transfer":
            return max(tx.amount * 0.01, 10.0) #Пусть комиссия 1 процент, минимум 10
        return max(tx.amount * 0.005, 1.0) #0.5 процентом иначе
    
    def _convert(self, tx, sender_currency, receiver_currency):
        pair = f"{sender_currency}/{receiver_currency}"
        rate = self.exchange_rates.get(pair)
        if rate is None:
            raise ValueError(f"Курс для пары {pair} не найден")
            
        tx.original_amount = tx.amount
        tx.amount *= rate
        tx.exchange_rate = rate
    
    def _run_bank_logic(self, tx):
        acc_from = self.bank._accounts.get(tx.sender)
        acc_to = self.bank._accounts.get(tx.receiver)

        amount_to_deduct = getattr(tx, 'original_amount', tx.amount) + tx.commission

        if getattr(tx, 'is_external', False) and tx.type == "transfer":
            external_fee = 50.0
            amount_to_deduct += external_fee

        amount_to_credit = tx.amount

        if tx.type == "transfer":
            if not acc_from:
                raise ValueError("Счёт отправителя не найден")
            if not acc_to:
                raise ValueError("Счёт получателя не найден")
            
            acc_from.withdraw(amount_to_deduct)
            acc_to.deposit(amount_to_credit)
            
        elif tx.type == "deposit":
            if not acc_to:
                raise ValueError("Счёт получателя не найден")
            acc_to.deposit(amount_to_credit)
            
        elif tx.type == "withdrawal":
            if not acc_from:
                raise ValueError("Счёт отправителя не найден")
            acc_from.withdraw(amount_to_deduct)

        return True

    def _log_error(self, tx, msg: str):
        self.error_log.append({
            "tx_id": tx.id,
            "timestamp": datetime.now().isoformat(),
            "error": msg
        })

class AuditLog:
    def __init__(self, 
                 log_file: str = "audit.json",
                 large_amount: float = 10000.0,
                 freq_limit: int = 5,
                 night_start: int = 0,
                 night_end: int = 5):
        
        self._logs = []
        self.log_file = log_file
        self.levels = ["INFO", "WARNING", "SECURITY", "CRITICAL"]
        
        self.large_amount = large_amount
        self.freq_limit = freq_limit
        self.night_start = night_start
        self.night_end = night_end
        self.known_accounts = set()

    def check_transaction(self, transaction, recent_ops_count: int = 0):
        flags = []
        hour = datetime.now().hour

        if transaction.amount >= self.large_amount:
            flags.append("Крупная сумма")
        if recent_ops_count >= self.freq_limit:
            flags.append("Частые операции")
        if transaction.receiver and transaction.receiver not in self.known_accounts:
            flags.append("Перевод на новый счёт")
            self.known_accounts.add(transaction.receiver)
        if self.night_start <= hour < self.night_end:
            flags.append("Ночная операция")

        return flags
    
    def calculate_risk_level(self, flags: list):
        if not flags: return "низкий"
        if len(flags) == 1: return "средний"
        return "высокий"

    def record(self, level: str, message: str, user_id: str = ""):
        self._logs.append({"time": datetime.now().isoformat(), "level": level, "msg": message, "user": user_id})
        with open(self.log_file, 'w', encoding='utf-8') as f:
            json.dump(self._logs, f, ensure_ascii=False, indent=2)

    def filter(self, level: str = None, user_id: str = None):
        res = []
        for log in self._logs:
            if level and log["level"] != level: continue
            if user_id and log["user"] != user_id: continue
            res.append(log)
        return res
    
    def get_suspicious_ops(self):
        return [log for log in self._logs if log["level"] in ("WARNING", "SECURITY")]

    def get_client_risk_profile(self, user_id: str):
        profile = {"низкий": 0, "средний": 0, "высокий": 0}
        for log in self._logs:
            if log["user"] == user_id:
                if log["level"] == "SECURITY": profile["высокий"] += 1
                elif log["level"] == "WARNING": profile["средний"] += 1
                else: profile["низкий"] += 1
        return profile

    def get_error_stats(self):
        stats = {}
        for log in self._logs:
            stats[log["level"]] = stats.get(log["level"], 0) + 1
        return stats
    


###Day7-визуализация###
class ReportBuilder:
    def __init__(self, bank, audit):
        self.bank = bank
        self.audit = audit

    def get_client_report(self, user_id: str):
        client = self.bank.get_client(user_id)
        accounts = [self.bank._accounts[aid] for aid in client._account_ids if aid in self.bank._accounts]
        return {
            "user_id": user_id,
            "name": client._full_name,
            "total_balance": sum(a._balance for a in accounts),
            "accounts": [{"id": a.user_id, "currency": a.currency, "balance": a._balance} for a in accounts],
            "risk_events": len([l for l in self.audit._logs if l["user"] == user_id])
        }

    def get_bank_report(self):
        return {
            "bank_name": self.bank.name,
            "total_clients": len(self.bank._clients),
            "total_accounts": len(self.bank._accounts),
            "global_balance": self.bank.get_total_balance(),
            "top_clients": self.bank.get_clients_ranking(3)
        }

    def get_risk_report(self):
        return {
            "total_events": len(self.audit._logs),
            "by_level": self.audit.get_error_stats(),
            "suspicious_count": len(self.audit.get_suspicious_ops()),
            "critical_events": self.audit.filter(level="SECURITY")
        }

    def export_to_json(self, data: dict, filename: str):
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def export_to_csv(self, data: dict, filename: str):
        if isinstance(data, dict): data = [data]
        with open(filename, 'w', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=data[0].keys())
            writer.writeheader()
            writer.writerows(data)

    def export_text(self, data: dict, filename: str):
        with open(filename, 'w', encoding='utf-8') as f:
            for k, v in data.items():
                f.write(f"{k}: {v}\n")

    def save_graph(self, output_dir: str = "results"):
        os.makedirs(output_dir, exist_ok=True)

        statuses = Counter(acc.status for acc in self.bank._accounts.values())
        plt.figure()
        plt.pie(statuses.values(), labels=statuses.keys())
        plt.title("Статусы счетов")
        plt.savefig(f"{output_dir}/accounts_status.png")
        plt.close()

        top = self.bank.get_clients_ranking(5)
        plt.figure()
        plt.bar([c["name"] for c in top], [c["total_balance"] for c in top])
        plt.title("Балансы топ-клиентов")
        plt.xticks(rotation=45)
        plt.savefig(f"{output_dir}/top_balances.png")
        plt.close()

        if self.audit._logs:
            days = [datetime.fromisoformat(l["time"]).strftime("%Y-%m-%d") for l in self.audit._logs] #//?
            day_counts = Counter(days)
            plt.figure()
            plt.plot(sorted(day_counts.keys()), [day_counts[d] for d in sorted(day_counts.keys())], marker='o')
            plt.title("Активность аудита по дням")
            plt.xlabel("Дата")
            plt.ylabel("Событий")
            plt.savefig(f"{output_dir}/audit_activity.png")
            plt.close()

        return f"Графики сохранены в {output_dir}/"
