from accounts.models import Account
from app_user.models import CustomUser
from django.db import transaction
from django.db.models import Q, QuerySet
from rest_framework import status
from rest_framework.authentication import (
    BasicAuthentication,
    SessionAuthentication,
    TokenAuthentication,
)
from rest_framework.generics import GenericAPIView, ListAPIView, RetrieveAPIView
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from debt.schemas import (
    DebtCreateAccountsSchema,
    DebtDetailSchema,
    DebtListSchema,
    DebtRepaySchema,
)
from debt.util import (
    create_debt_accounts,
    create_debt_or_lend_transfer,
    repay_debt,
)

from .models import Debt
from .serializers import (
    CreditPlanRequestSerializer,
    DebtCreateSerializer,
    DebtDetailSerializer,
    DebtListSerializer,
    DebtRepaymentSerializer,
    SuccessResponseSerializer,
)
from .services import CreditStrategyService

# Должны соответствовать choices поля Debt.debt_type
DEBT_TYPE_DEBT = "debt"
DEBT_TYPE_LEND = "lend"
DEBT_TYPE_CHOICES = (DEBT_TYPE_DEBT, DEBT_TYPE_LEND)

AUTHENTICATION_CLASSES = (
    TokenAuthentication,
    BasicAuthentication,
    SessionAuthentication,
)


class AccountPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = "page_size"
    max_page_size = 100


class DebtAuthMixin:
    """Единые auth/permissions для всех вьюх приложения debt."""

    permission_classes = (IsAuthenticated,)
    authentication_classes = AUTHENTICATION_CLASSES


@DebtCreateAccountsSchema
class CreateDebtAccountsView(DebtAuthMixin, APIView):
    """Идемпотентно создаёт пользователю счета debt и lend."""

    # Только для OpenAPI-документации ответа
    serializer_class = SuccessResponseSerializer

    def post(self, request) -> Response:
        try:
            create_debt_accounts(request.user)
        except ValueError as exc:
            # Ожидаемая доменная ошибка сервиса
            return Response(
                {"status": "error", "message": str(exc)},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response(
            {
                "status": "success",
                "message": "Счета для долга и кредита успешно созданы",
            },
            status=status.HTTP_201_CREATED,
        )


class CreateDebtView(DebtAuthMixin, GenericAPIView):
    """Создание долга или займа."""

    serializer_class = DebtCreateSerializer

    @staticmethod
    def _ensure_debt_accounts_exist(user: CustomUser) -> bool:
        """
        Проверяет наличие счетов debt/lend и создаёт их при отсутствии.
        Возвращает True, если потребовалось создание.
        """
        existing = set(
            Account.objects.filter(
                user=user, name__in=DEBT_TYPE_CHOICES
            ).values_list("name", flat=True)
        )
        if existing == set(DEBT_TYPE_CHOICES):
            return False
        create_debt_accounts(user)
        return True

    def post(self, request) -> Response:
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        with transaction.atomic():
            self._ensure_debt_accounts_exist(request.user)
            answer, status_code = create_debt_or_lend_transfer(
                request.user, serializer.validated_data
            )
        return Response(data=answer, status=status_code)


@DebtRepaySchema
class RepayDebtView(DebtAuthMixin, GenericAPIView):
    """Погашение (возврат) долга."""

    serializer_class = DebtRepaymentSerializer

    def post(self, request) -> Response:
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        with transaction.atomic():
            answer, status_code = repay_debt(
                request.user, serializer.validated_data
            )
        return Response(data=answer, status=status_code)


@DebtListSchema
class DebtListView(DebtAuthMixin, ListAPIView):
    """Список долгов пользователя."""

    pagination_class = AccountPagination
    serializer_class = DebtListSerializer

    def get_queryset(self) -> QuerySet:
        user = self.request.user
        queryset = Debt.objects.select_related(
            "transfer",
            "transfer__source_account",
            "transfer__destination_account",
        )

        debt_type = self.request.query_params.get("type")
        if debt_type in DEBT_TYPE_CHOICES:
            return queryset.filter(
                transfer__source_account__user=user,
                transfer__destination_account__name=debt_type,
            )
        return queryset.filter(
            Q(transfer__source_account__user=user)
            | Q(transfer__destination_account__user=user)
        )


@DebtDetailSchema
class DebtDetailView(DebtAuthMixin, RetrieveAPIView):
    """Детальная информация о долге."""

    serializer_class = DebtDetailSerializer
    lookup_url_kwarg = "debt_id"
    lookup_field = "id"

    def get_queryset(self) -> QuerySet:
        return Debt.objects.select_related(
            "transfer__source_account",
            "transfer__source_account__user",
            "transfer__destination_account",
            "transfer__destination_account__user",
        )

    def retrieve(self, request, *args, **kwargs) -> Response:
        debt = self.get_object()  # 404 если не существует
        user = request.user
        if (
            debt.transfer.source_account.user != user
            and debt.transfer.destination_account.user != user
        ):
            return Response(
                {"status": "error", "message": "Нет доступа к этому долгу"},
                status=status.HTTP_403_FORBIDDEN,
            )
        serializer = self.get_serializer(debt)
        return Response(serializer.data)


class CreditPlanSimulateView(DebtAuthMixin, GenericAPIView):
    """Симулятор плана погашения кредитов."""

    serializer_class = CreditPlanRequestSerializer

    def post(self, request) -> Response:
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        service = CreditStrategyService(
            user=request.user,
            monthly_budget=serializer.validated_data["monthly_payment"],
            strategy=serializer.validated_data["strategy"],
        )
        result = service.simulate()
        if "error" in result:
            return Response(
                {"status": "error", "message": result["error"]},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response(result)
