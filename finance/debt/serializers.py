from accounts.models import Account
from rest_framework import serializers
from transfer.models import Transfer

from .models import Debt

DEBT_TYPE_DEBT = "debt"
DEBT_TYPE_LEND = "lend"
DEBT_TYPE_CHOICES = (DEBT_TYPE_DEBT, DEBT_TYPE_LEND)

STATUS_SUCCESS = "success"
STATUS_ERROR = "error"
STATUS_CHOICES = (STATUS_SUCCESS, STATUS_ERROR)

STRATEGY_CHOICES = ("avalanche", "snowball")


def _get_request_user(serializer):
    """
    Возвращает пользователя из контекста сериализатора или None.

    Нужен для проверки владения объектом в validate-методах.
    None означает, что сериализатор используется вне запроса
    (например, в тестах или админке) — проверку владения пропускаем.
    """
    request = serializer.context.get("request")
    return getattr(request, "user", None)


class DebtCreateSerializer(serializers.Serializer):
    """Валидация входных данных при создании долга/займа."""

    account_id = serializers.IntegerField(min_value=1)
    type = serializers.ChoiceField(choices=DEBT_TYPE_CHOICES)
    amount = serializers.DecimalField(
        max_digits=10, decimal_places=2, min_value=0.01
    )
    description = serializers.CharField(max_length=100)
    date = serializers.DateField()

    def validate_account_id(self, value):
        account = (
            Account.objects
            .only("id", "deleted_at", "user_id")
            .filter(pk=value)
            .first()
        )
        if account is None:
            raise serializers.ValidationError("Счёт не найден.")
        if account.deleted_at is not None:
            raise serializers.ValidationError(
                "Нельзя создавать долг с архивным счётом."
            )

        user = _get_request_user(self)
        if user is not None and account.user_id != user.id:
            raise serializers.ValidationError(
                "Счёт принадлежит другому пользователю."
            )
        return value


class DebtRepaymentSerializer(serializers.Serializer):
    """Валидация входных данных при погашении долга."""

    debt_id = serializers.IntegerField(min_value=1)
    amount = serializers.DecimalField(
        max_digits=10, decimal_places=2, min_value=0.01
    )
    type = serializers.ChoiceField(choices=DEBT_TYPE_CHOICES)

    def validate(self, attrs):
        debt = (
            Debt.objects
            .select_related(
                "transfer__source_account",
                "transfer__destination_account",
            )
            .only(
                "id",
                "remaining_amount",
                "transfer__source_account__user_id",
                "transfer__destination_account__user_id",
            )
            .filter(pk=attrs["debt_id"])
            .first()
        )
        if debt is None:
            raise serializers.ValidationError(
                {"debt_id": "Долг не найден."}
            )

        # Проверка владения: пользователь должен быть участником перевода
        user = _get_request_user(self)
        if user is not None:
            source_user_id = debt.transfer.source_account.user_id
            destination_user_id = debt.transfer.destination_account.user_id
            if user.id not in (source_user_id, destination_user_id):
                raise serializers.ValidationError(
                    {"debt_id": "Нет доступа к этому долгу."}
                )

        if attrs["amount"] > debt.remaining_amount:
            raise serializers.ValidationError(
                {"amount": "Сумма превышает оставшуюся к погашению."}
            )
        return attrs


class AccountShortSerializer(serializers.ModelSerializer):
    """Краткое представление счёта (вложенно в переводы/долги)."""

    class Meta:
        model = Account
        fields = ("id", "name")
        read_only_fields = fields
        ref_name = "DebtAccountShort"


class AccountDetailSerializer(serializers.ModelSerializer):
    """Полное представление счёта."""

    class Meta:
        model = Account
        fields = ("id", "name", "balance", "user")
        read_only_fields = fields
        ref_name = "DebtAccountDetail"


class TransferListSerializer(serializers.ModelSerializer):
    """Краткое представление перевода (для списка долгов)."""

    source_account = AccountShortSerializer(read_only=True)
    destination_account = AccountShortSerializer(read_only=True)

    class Meta:
        model = Transfer
        fields = ("amount", "timestamp", "source_account", "destination_account")
        read_only_fields = fields


class TransferDetailSerializer(serializers.ModelSerializer):
    """Полное представление перевода (для карточки долга)."""

    source_account = AccountDetailSerializer(read_only=True)
    destination_account = AccountDetailSerializer(read_only=True)

    class Meta:
        model = Transfer
        fields = (
            "id",
            "source_account",
            "destination_account",
            "amount",
            "timestamp",
        )
        read_only_fields = fields


class DebtListSerializer(serializers.ModelSerializer):
    """Краткое представление долга для списка."""

    transfer = TransferListSerializer(read_only=True)

    class Meta:
        model = Debt
        fields = (
            "id",
            "transfer",
            "borrower_description",
            "remaining_amount",
            "debt_type",
        )
        read_only_fields = fields


class DebtDetailSerializer(serializers.ModelSerializer):
    """Полное представление долга."""

    transfer = TransferDetailSerializer(read_only=True)

    class Meta:
        model = Debt
        fields = (
            "id",
            "transfer",
            "borrower_description",
            "remaining_amount",
            "debt_type",
        )
        read_only_fields = fields


class SuccessResponseSerializer(serializers.Serializer):
    """Универсальный ответ об успешной операции."""

    status = serializers.ChoiceField(choices=STATUS_CHOICES)
    message = serializers.CharField(max_length=1000)


class CreditPlanRequestSerializer(serializers.Serializer):
    """Запрос на расчёт плана погашения кредитов."""

    monthly_payment = serializers.DecimalField(
        max_digits=10, decimal_places=2, min_value=0.01
    )
    strategy = serializers.ChoiceField(
        choices=STRATEGY_CHOICES, default="avalanche"
    )
