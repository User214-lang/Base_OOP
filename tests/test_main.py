import sys
import os
import time
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))
from main import Bank, Client, BankAccount, AccountFrozenError, InvalidOperationError, InsufficientFundsError, InvestmentAccount
from main import SavingsAccount, PremiumAccount
from main import Transaction, TransactionQueue, TransactionProcessor, AuditLog
from main import Bank, ReportBuilder
from datetime import datetime
from datetime import timedelta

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


######################Day_3###########################################


    bank = Bank("TestBank")
    print("Стандартный случай")
    print("Добавление клиентов...")
    c1 = Client("Иван Иванов", age=25, user_id="u1")
    c2 = Client("Петр Петров", age=30, user_id="u2")
    c1.password = "1234"
    c2.password = "5678"
    uid1 = bank.add_client(c1)
    uid2 = bank.add_client(c2)

    print("Клиенты добавлены")

    print("Открытие счетов")
    acc1 = BankAccount(data="Иван", balance=10000, currency="RUB", status="active", user_id="acc_rub")
    acc2 = BankAccount(data="Иван", balance=5000,  currency="USD", status="active", user_id="acc_usd")
    acc3 = BankAccount(data="Петр", balance=20000, currency="EUR", status="active", user_id="acc_eur")
    bank.open_account("u1", acc1)
    bank.open_account("u1", acc2)
    bank.open_account("u2", acc3)
    print("Счета добавлены")

    print("Вход по верному паролю")
    assert bank.authenticate_client("u1", "1234") == True
    print("Вход выполнен успешно")


    print("ввод паролей")
    try:
        bank.authenticate_client("u2", "wrong1")
    except ValueError as e:
        print(f"первая ошибка: {e}")

    try:
        bank.authenticate_client("u2", "wrong2")
    except ValueError as e:
        print(f"вторая ошибка: {e}")

    try:
        bank.authenticate_client("u2", "wrong3")
    except InvalidOperationError as e:
        print(f"Блокировка: {e}")

    try:
        bank.authenticate_client("u2", "5678")
    except InvalidOperationError as e:
        print(f"Доступ заблокирован: {e}")

    print("Заморозка, разморозка, закрытие")

    bank.freeze_account(acc1.user_id, "u1")
    assert acc1.status == "frozen"
    print(f"Счёт разморожен. Статус: {acc2.status}")

    bank.unfreeze_account(acc2.user_id, "u1")
    assert acc2.status == "active"
    print(f"Счёт разморожен. Статус: {acc1.status}")

    bank.close_account(acc3.user_id, "u2")
    assert acc3.status == "close"
    print(f"Счёт закрыт. Статус: {acc3.status}")

    print("Поиск счетов")
    rub_accs = bank.search_accounts(currency="RUB")
    assert len(rub_accs) == 1
    print(f"Найдено RUB счетов: {len(rub_accs)}")

    active_accs = bank.search_accounts(status="active")
    print(f"Найдено активных счетов: {len(active_accs)}")

    print("Баланс и рейтинг")
    total_u1 = bank.get_total_balance("u1")
    assert total_u1 == 15000.0
    print(f"Баланс клиента u1: {total_u1}")

    total_bank = bank.get_total_balance()
    print(f"Общий баланс банка: {total_bank}")

    ranking = bank.get_clients_ranking(top_n=2)
    assert len(ranking) == 2
    print(f"Топ клиент: {ranking[0]['name']} (Баланс: {ranking[0]['total_balance']})\n")


#####################Day4
    tx_bank = Bank("TxBank")
    tx_c1 = Client("Иван Иванов", age=20, user_id="tx_u1"); tx_c1.password = "0000"
    tx_c2 = Client("Петр Петров", age=42, user_id="tx_u2"); tx_c2.password = "0000"
    tx_bank.add_client(tx_c1)
    tx_bank.add_client(tx_c2)

    tx_norm = BankAccount("Иван Иванов", 5000, "RUB", user_id="tx_norm")
    tx_prem = PremiumAccount("Петр Петров", 200, "USD", overdraft_limit=3000, user_id="tx_prem")
    tx_froz = BankAccount("123 123", 1000, "EUR", status="frozen", user_id="tx_froz")

    tx_bank.open_account("tx_u1", tx_norm)
    tx_bank.open_account("tx_u2", tx_prem)
    tx_bank.open_account("tx_u1", tx_froz)

    txs = [
        Transaction("transfer", 500, "RUB", sender="tx_norm", receiver="tx_prem"),
        Transaction("deposit", 2000, "RUB", receiver="tx_norm"),
        Transaction("withdrawal", 1000, "RUB", sender="tx_norm"),
        Transaction("transfer", 100, "RUB", sender="tx_norm", receiver="tx_froz"),
        Transaction("withdrawal", 99999, "RUB", sender="tx_norm"),
        Transaction("withdrawal", 2500, "USD", sender="tx_prem"),
        Transaction("transfer", 300, "RUB", sender="tx_norm", receiver="tx_prem"),
        Transaction("deposit", 100, "USD", receiver="tx_prem"),
        Transaction("withdrawal", 10000, "RUB", sender="tx_norm"),
        Transaction("transfer", 50, "RUB", sender="tx_norm", receiver="tx_prem")
    ]
    
    txs[6].is_external = True
    txs[9].delay_seconds = 1

    queue = TransactionQueue()
    processor = TransactionProcessor(bank=tx_bank, exchange_rates={"RUB/USD": 0.011}, max_retries=2)

    for tx in txs:
        delay = getattr(tx, "delay_seconds", 0)
        pr = 10 if tx.type == "withdrawal" else 5
        queue.add(tx, priority=pr, delay_seconds=delay)

    processed = 0
    while len(queue._pending) > 0:
        ready = queue.get_ready()
        if not ready:
            time.sleep(0.2)
            continue
        for tx in ready:
            ok = processor.process(tx)
            print(f"{'OK' if ok else 'NO'} {tx.type:12} | {tx.status:10} | {tx.reason or '-'}")
            processed += 1

    print(f"\nИтог: обработано {processed}, ошибок в логе: {len(processor.error_log)}")
    print(f"tx_norm: {tx_norm._balance} RUB, tx_prem: {tx_prem._balance} USD")
    
    assert len(processor.error_log) >= 3, "Ошибки не зафиксированы в логе"
    assert tx_prem._balance < 0, "Premium-счёт должен уйти в минус"
    assert tx_norm._balance >= 0, "Обычный счёт не должен уйти в минус"
    print("Тесты транзакций пройдены успешно!\n")


###Day5#######
    audit = AuditLog("day5_audit.json")

    txs = [
        #5 обычных
        Transaction("transfer", 500, "RUB", sender="tx_norm", receiver="tx_prem"),
        Transaction("deposit", 200, "RUB", receiver="tx_norm"),
        Transaction("withdrawal", 100, "RUB", sender="tx_norm"),
        Transaction("transfer", 300, "RUB", sender="tx_norm", receiver="tx_prem"),
        Transaction("deposit", 150, "RUB", receiver="tx_norm"),

        #5 подозрительных
        Transaction("transfer", 15000, "RUB", sender="tx_norm", receiver="tx_prem"),
        Transaction("transfer", 400, "RUB", sender="tx_norm", receiver="new_acc_001"),
        Transaction("transfer", 500, "RUB", sender="tx_norm", receiver="tx_prem"),
        Transaction("withdrawal", 200, "RUB", sender="tx_norm"),
        Transaction("transfer", 5000000000, "RUB", sender="tx_norm", receiver="new_acc_002")
    ]

    blocked = 0
    warned = 0
    print("Запуск анализа")
    for i, txs in enumerate(txs):
        ops_count = 6 if i >= 7 else 0
        flags = audit.check_transaction(tx, recent_ops_count=ops_count)
        risk = audit.calculate_risk_level(flags)

        if risk == "высокий":
            audit.record("SECURITY", f"Операция заблокирована: {', '.join(flags)}", tx.sender)
            blocked += 1
            print(f"Транзакция {i+1} заблокирована")
        elif flags:
            audit.record("WARNING", f"Подозрение: {', '.join(flags)}", tx.sender)
            warned += 1
            print(f"Транзакция {i+1} добавлена в лог")
        else:
            audit.record("INFO", "Обычная операция", tx.sender)
            print(f"Транзакция {i+1} прошла")


    assert len(audit.get_suspicious_ops()) == warned + blocked, "Количество подозрительных операций не совпадает"
    print(f"Подозрительных в логе: {len(audit.get_suspicious_ops())}")

    profile = audit.get_client_risk_profile("tx_norm")
    assert profile["высокий"] > 0 or profile["средний"] > 0, "Риск-профиль не обновился"
    print(f"Риск-профиль tx_norm: {profile}")

    stats = audit.get_error_stats()
    print(f"Статистика логов: {stats}")
    assert len(audit.filter(level="SECURITY")) == blocked, "Фильтр SECURITY не работает"
    print("Тесты аудита и рисков пройдены успешно!\n")




###Day6######

    example_bank = Bank("ExampleBank")
    example_audit = AuditLog("example_audit.json", large_amount=50000, freq_limit=4)

    example_clients = [
    Client("Анна", age=28, user_id="d1"),
    Client("Борис", age=35, user_id="d2"),
    Client("Виктор", age=42, user_id="d3"),
    Client("Галина", age=31, user_id="d4"),
    Client("Дмитрий", age=29, user_id="d5"),
]

    for c in example_clients:
        c.password = "123"
        example_bank.add_client(c)

    example_accounts = [
        BankAccount("u1", 10000, "RUB", user_id="a1"),
        BankAccount("u1", 5000, "USD", user_id="a2"),
        PremiumAccount("Борис", 20000, "RUB", overdraft_limit=5000, user_id="a3"),
        PremiumAccount("Борис", 3000, "EUR", overdraft_limit=2000, user_id="a4"),
        SavingsAccount("Виктор", 50000, "RUB", min_balance=10000, user_id="a5"),
        BankAccount("Виктор", 1500, "USD", user_id="a6"),
        BankAccount("Галина", 8000, "RUB", user_id="a7"),
        PremiumAccount("Галина", 12000, "USD", overdraft_limit=3000, user_id="a8"),
        InvestmentAccount("Дмитрий", 100000, "RUB", user_id="a9"),
        BankAccount("Дмитрий", 2000, "EUR", user_id="a10"),
        BankAccount("Анна", 3000, "EUR", user_id="a11"),
        BankAccount("Борис", 1000, "RUB", user_id="a12"),
        SavingsAccount("Виктор", 25000, "USD", min_balance=5000, user_id="a13"),
        BankAccount("Галина", 4000, "RUB", user_id="a14"),
        BankAccount("Дмитрий", 6000, "USD", user_id="a15"),
    ]

    data = [
        ("d1", ["a1","a2","a11"]), ("d2", ["a3","a4","a12"]),
        ("d3", ["a5","a6","a13"]), ("d4", ["a7","a8","a14"]),
        ("d5", ["a9","a10","a15"])
    ]

    for uid, aids in data:
        for acc in example_accounts:
            if acc.user_id in aids:
                example_bank.open_account(uid, acc)


    print("ввод 40 транзакций...")
    example_txs=[]

    #Нормальные операции
    for i in range(25):
        tx_type = ["transfer","deposit","withdrawal"][i%3]
        sender = f"a{(i%15)+1}" if tx_type != "deposit" else None
        receiver = f"a{(i%15)+2}" if tx_type != "withdrawal" else None
        if receiver and int(receiver[1:]) > 15: receiver = "a1"
        example_txs.append(Transaction(tx_type, 100+i*10, "RUB", sender, receiver))

    #Ошибочные операции
    example_txs.append(Transaction("withdrawal", 999999, "RUB", sender="a1"))
    example_txs.append(Transaction("transfer", 500, "RUB", sender="a99", receiver="a1"))
    example_txs.append(Transaction("deposit", 1000, "RUB", receiver="a99"))
    example_txs.append(Transaction("withdrawal", 100, "RUB", sender="a1"))
    example_txs.append(Transaction("withdrawal", 100, "RUB", sender="a1"))
    example_txs.append(Transaction("withdrawal", 100, "RUB", sender="a1"))
    example_txs.append(Transaction("withdrawal", 100, "RUB", sender="a1"))
    example_txs.append(Transaction("transfer", 100, "RUB", sender="a1", receiver="a99"))

    #Подозрительные
    example_txs.append(Transaction("transfer", 75000, "RUB", sender="a1", receiver="a2"))
    example_txs.append(Transaction("transfer", 120000, "RUB", sender="a3", receiver="new_ext_01"))
    example_txs.append(Transaction("withdrawal", 60000, "RUB", sender="a5"))
    example_txs.append(Transaction("transfer", 500, "RUB", sender="a1", receiver="new_ext_02"))
    example_txs.append(Transaction("transfer", 500, "RUB", sender="a1", receiver="new_ext_03", is_external=True))
    example_txs.append(Transaction("transfer", 500, "RUB", sender="a1", receiver="new_ext_04"))
    example_txs.append(Transaction("transfer", 500, "RUB", sender="a1", receiver="new_ext_05"))

    print("Обработка...")
    queue = TransactionQueue()
    processor = TransactionProcessor(bank=example_bank, audit=example_audit, max_retries=2)
    
    for tx in example_txs:
        priority = 10 if tx.type == "withdrawal" else 5
        delay = 0.1 if tx.amount > 50000 else 0
        queue.add(tx, priority=priority, delay_seconds=delay)


    stats = {"ok":0, "fail":0, "suspicious":0}
    for i in range(len(example_txs) + 5):
        ready = queue.get_ready()
        if not ready:
            time.sleep(0.2)
            if len(queue._pending) == 0: break
            continue
        for tx in ready:
            
            ok = processor.process(tx)
            status = "OK" if ok else "FAIL"
            if ok: stats["ok"] += 1
            else: stats["fail"] += 1
        
    
            if tx.id.endswith("0") or tx.id.endswith("5"):
                reason = f" | {tx.reason}" if tx.reason else ""
                print(f"  {status} {tx.type:10} {tx.amount:8} {tx.currency} {reason}")
        
    stats["suspicious"] = len([log for log in example_audit._logs if log["level"] in ("WARNING", "SECURITY")])
    
    print(f"\nОбработано: {stats['ok']}| {stats['fail']}| {stats['suspicious']} подозрительных")


    print("Операции над пользователями")
    print("\n Просмотр первого клиента d1")
    user1 = example_bank.get_client("d1")
    print(f"   Счета: {len(user1._account_ids)}")
    for aid in user1._account_ids:
        acc = example_bank._accounts[aid]
        print(f"    {aid}: {acc._balance} {acc.currency} [{acc.status}]")
    
    print(f"\nИстория операций user1:")
    user1_logs = example_audit.filter(user_id="a1")
    for log in user1_logs[-5:]:
        print(f"   [{log['level']}] {log['msg'][:50]}...")
    
    print(f"\nПодозрительные операции по user1")
    for log in example_audit.get_suspicious_ops():
        if log["user"] == "a1":
            print(f"    {log['msg']}")

    print("\nТОП-3 клиентов по балансу:")
    top = example_bank.get_clients_ranking(top_n=3)
    for i, c in enumerate(top, 1):
        print(f"   {i}. {c['name']}: {c['total_balance']:.0f} (счетов: {c['accounts_count']})")
    
    print(f"\nСтатистика транзакций:")
    print(f"   Всего в логе: {len(example_audit._logs)}")
    print(f"   По уровням: {example_audit.get_error_stats()}")
    
    print(f"\nОбщий баланс банка: {example_bank.get_total_balance():.2f}")
    
    assert stats["ok"] > 20, "Ошибки в нормальных операциях"
    assert stats["suspicious"] >= 5, "Ошибка в подозрительных операциях"
    assert len(example_audit.filter(level="SECURITY")) > 0, "Нет security в аудите"
    print("Тесты Day6 пройдены")


    example_bank.freeze_account("a5", "d3")
    example_bank.freeze_account("a9", "d5")
    example_bank.close_account("a12", "d2")
    for i in range(5):
        fake_date = (datetime.now() - timedelta(days=i)).isoformat()
        example_audit._logs.append({
            "time": fake_date,
            "level": ["INFO", "WARNING"][i % 2],
            "msg": f"Тестовое событие {i}",
            "user": f"a{i+1}"
    })


## Day7  тестирование####


    builder = ReportBuilder(example_bank, example_audit)

    client_rep = builder.get_client_report("d1")
    builder.export_to_json(client_rep, "reports/client_d1.json")
    builder.export_text(client_rep, "reports/client_d1.txt")
    print("Отчёт клиента d1 сохранён")

    bank_rep = builder.get_bank_report()
    builder.export_to_csv([bank_rep], "reports/bank_summary.csv")
    print("Отчет отчёт по банку сохранён")

    risk_rep = builder.get_risk_report()
    builder.export_to_json(risk_rep, "reports/risk_audit.json")
    print(f"Всего транзакций: {risk_rep['total_events']}, подозрительных: {risk_rep['suspicious_count']}")

    chart_msg = builder.save_graph("results")
    print(chart_msg)

    files_created = [
        "reports/client_d1.json", "reports/bank_summary.csv", 
        "reports/risk_audit.json", "results/accounts_status.png", 
        "results/top_balances.png", "results/audit_activity.png"
    ]
    
    for f in files_created:
        assert os.path.exists(f), f"Ошибка, файл {f} не создан"
    
    print("\nДень 7 тесты пройдены")


    print("All tests passed!")




if __name__ == "__main__":
    main()
