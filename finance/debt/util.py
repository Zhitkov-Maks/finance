from datetime import datetime
from decimal import Decimal

from accounts.models import Account
from app_user.models import CustomUser
from django.db import transaction
from django.db.models import F
from django.utils import timezone
from transfer.models import Transfer

from debt.models import Debt


def create_debt_accounts(user: CustomUser) -> tuple:
    """
    Создает два новых счета у пользователя для взятия и дачи в долг.

    :param user: Пользователь у которого создаем счета.
    """
    with transaction.atomic():
        # Проверка существования счетов
        debt_account, _ = Account.objects.get_or_create(
            user=user,
            name="debt",
            defaults={
                "balance": 0,
                "is_active": False,
                "is_system_account": True
            }
        )
        lend_account, _ = Account.objects.get_or_create(
            user=user,
            name="lend",
            defaults={
                "balance": 0,
                "is_active": False,
                "is_system_account": True
            }
        )

        return debt_account, lend_account


def create_debt_or_lend_transfer(user: CustomUser, data: dict) -> tuple:
    """
    Создание нового перевода между счетами при работе с долгами.

    :param user: Пользователь у которого проходит операция с долгами.
    :param data: Словарь с данными для перевода.
    """
    try:
        used_account: Account = Account.objects.get(
            id=data["account_id"], user=user
        )
    except Account.DoesNotExist:
        return {"status": "error", "message": "Счет не найден"}, 404

    account_name = data["type"]
    credit_account: Account = Account.objects.get(user=user, name=account_name)

    datetime_obj = datetime.combine(data["date"], datetime.min.time())
    aware_datetime = timezone.make_aware(
        datetime_obj,
        timezone=timezone.get_current_timezone()
    )
    amount = data["amount"]
    debt_type = Debt.CREDIT
    with transaction.atomic():
        if account_name == "debt":
            transfer = Transfer.objects.create(
                source_account=credit_account,
                destination_account=used_account,
                amount=amount,
                timestamp=aware_datetime,
            )
        else:
            debt_type = Debt.LEND
            transfer = Transfer.objects.create(
                source_account=used_account,
                destination_account=credit_account,
                amount=amount,
                timestamp=aware_datetime,
            )
        Account.objects.filter(pk=transfer.source_account_id).update(
            balance=F("balance") - amount
        )
        Account.objects.filter(pk=transfer.destination_account_id).update(
            balance=F("balance") + amount
        )
    Debt.objects.create(
        transfer=transfer,
        borrower_description=data["description"],
        remaining_amount=amount,
        debt_type=debt_type
    )
    return {"status": "success", "message": "Долг успешно создан"}, 201


def repay_debt(user: CustomUser, data: dict) -> tuple:
    """Погашение долга (полное или частичное)."""
    amount = Decimal(str(data["amount"]))
    ZERO = Decimal("0")
    if amount <= ZERO:
        return {"status": "error", "message": "Сумма должна быть положительной"}, 400

    try:
        with transaction.atomic():
            debt = (
                Debt.objects
                .select_for_update()
                .select_related(
                    "transfer__source_account",
                    "transfer__destination_account",
                )
                .get(id=data["debt_id"])
            )
    except Debt.DoesNotExist:
        return {"status": "error", "message": "Долг не найден"}, 404

    debt_transfer: Transfer = debt.transfer
    if debt_transfer.destination_account.user != user:
        return {"status": "error", "message": "Нет доступа к этому долгу"}, 403

    amount = min(amount, debt.remaining_amount)
    if amount <= ZERO:
        return {"status": "error", "message": "Долг уже погашен"}, 400

    source_account: Account = debt_transfer.destination_account  # счёт пользователя
    dest_account: Account = debt_transfer.source_account         # счёт долга

    with transaction.atomic():
        Transfer.objects.create(
            source_account=source_account,
            destination_account=dest_account,
            amount=amount,
            timestamp=timezone.now(),
        )
        Account.objects.filter(pk=source_account.pk).update(
            balance=F("balance") - amount
        )
        Account.objects.filter(pk=dest_account.pk).update(
            balance=F("balance") + amount
        )
        if amount == debt.remaining_amount:
            debt.delete()
        else:
            debt.remaining_amount = F("remaining_amount") - amount
            debt.save(update_fields=["remaining_amount"])

    return {"status": "success", "message": "Долг успешно погашен"}, 201
