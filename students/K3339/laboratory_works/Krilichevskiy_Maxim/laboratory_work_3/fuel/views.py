from django.db.models import Count, Prefetch, ProtectedError
from django.shortcuts import get_object_or_404
from rest_framework import viewsets
from rest_framework.generics import ListAPIView, ListCreateAPIView, RetrieveUpdateDestroyAPIView
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import (
    AutoBase,
    Car,
    Counterparty,
    DistributionSheet,
    Driver,
    Employee,
    FuelIssue,
    FuelType,
    Garage,
    Waybill,
)
from .queries import (
    drivers_refueled_on_same_days,
    fuel_totals_by_type,
    fuel_totals_by_waybill,
    driver_refueling_history,
    fuel_distribution_report,
)
from .serializers import (
    AutoBaseDetailSerializer,
    AutoBaseSummarySerializer,
    CarSerializer,
    CounterpartySerializer,
    DateRangeSerializer,
    DistributionSheetSerializer,
    DriverRefuelingHistorySerializer,
    DriverSerializer,
    DriverSummarySerializer,
    EmployeeSerializer,
    FuelDistributionReportSerializer,
    FuelIssueSerializer,
    FuelTypeSerializer,
    FuelTypeTotalsSerializer,
    GarageSerializer,
    WaybillDetailSerializer,
    WaybillFuelTotalsSerializer,
    WaybillSerializer,
    WaybillWithDriverSerializer,
    WaybillWithFuelSerializer,
)


class ProtectedDeleteMixin:
    """Возвращает HTTP 409 при попытке удалить запись, на которую ссылаются другие объекты."""

    protected_message = "Нельзя удалить запись, так как она используется в других документах."

    def destroy(self, request, *args, **kwargs):
        try:
            return super().destroy(request, *args, **kwargs)
        except ProtectedError:
            return Response({"detail": self.protected_message}, status=409)


# Возвращает список автобаз с числом автомобилей, гаражей и водителей, а также создаёт автобазу.
class AutoBaseListView(ListCreateAPIView):
    serializer_class = AutoBaseSummarySerializer

    # Подсчитывает автомобили, гаражи и водителей по автобазам и сортирует результат по коду.
    def get_queryset(self):
        return AutoBase.objects.annotate(
            car_count=Count("cars", distinct=True),
            garage_count=Count("garages", distinct=True),
            driver_count=Count("drivers", distinct=True),
        ).order_by("code")


# Карточка автобазы (с гаражами, автомобилями и водителями), редактирование и удаление.
class AutoBaseDetailView(ProtectedDeleteMixin, RetrieveUpdateDestroyAPIView):
    queryset = AutoBase.objects.prefetch_related("garages", "cars", "drivers")
    serializer_class = AutoBaseDetailSerializer
    protected_message = "Нельзя удалить автобазу, пока к ней привязаны гаражи, автомобили или водители."


class GarageViewSet(ProtectedDeleteMixin, viewsets.ModelViewSet):
    serializer_class = GarageSerializer
    protected_message = "Нельзя удалить гараж, пока к нему привязаны сотрудники или ведомости."

    def get_queryset(self):
        qs = Garage.objects.select_related("autobase").order_by("autobase__code", "name")
        autobase_id = self.request.query_params.get("autobase")
        if autobase_id:
            qs = qs.filter(autobase_id=autobase_id)
        return qs


class CarViewSet(ProtectedDeleteMixin, viewsets.ModelViewSet):
    serializer_class = CarSerializer
    protected_message = "Нельзя удалить автомобиль, который указан в путевых листах."

    def get_queryset(self):
        qs = Car.objects.select_related("autobase").order_by("autobase__code", "reg_number")
        autobase_id = self.request.query_params.get("autobase")
        if autobase_id:
            qs = qs.filter(autobase_id=autobase_id)
        return qs


class DriverViewSet(ProtectedDeleteMixin, viewsets.ModelViewSet):
    serializer_class = DriverSerializer
    protected_message = "Нельзя удалить водителя, у которого есть путевые листы."

    def get_queryset(self):
        qs = Driver.objects.select_related("autobase").order_by("last_name", "first_name")
        autobase_id = self.request.query_params.get("autobase")
        if autobase_id:
            qs = qs.filter(autobase_id=autobase_id)
        return qs


class EmployeeViewSet(ProtectedDeleteMixin, viewsets.ModelViewSet):
    serializer_class = EmployeeSerializer
    protected_message = "Нельзя удалить сотрудника, который подписывал раздаточные ведомости."

    def get_queryset(self):
        qs = Employee.objects.select_related("garage", "garage__autobase", "user").order_by(
            "last_name", "first_name"
        )
        garage_id = self.request.query_params.get("garage")
        if garage_id:
            qs = qs.filter(garage_id=garage_id)
        position = self.request.query_params.get("position")
        if position:
            qs = qs.filter(position__iexact=position)
        return qs


class CounterpartyViewSet(ProtectedDeleteMixin, viewsets.ModelViewSet):
    queryset = Counterparty.objects.order_by("name")
    serializer_class = CounterpartySerializer
    protected_message = "Нельзя удалить контрагента, указанного в путевых листах."


class DistributionSheetViewSet(ProtectedDeleteMixin, viewsets.ModelViewSet):
    serializer_class = DistributionSheetSerializer
    protected_message = "Нельзя удалить ведомость, пока в ней есть позиции выдачи ГСМ."

    def get_queryset(self):
        qs = (
            DistributionSheet.objects.select_related("garage", "garage__autobase", "fueler")
            .prefetch_related(
                Prefetch(
                    "issues",
                    queryset=FuelIssue.objects.select_related(
                        "waybill", "waybill__car", "waybill__driver", "fuel_type"
                    ).order_by("pk"),
                )
            )
            .order_by("-date", "-pk")
        )
        garage_id = self.request.query_params.get("garage")
        if garage_id:
            qs = qs.filter(garage_id=garage_id)
        return qs


class FuelIssueViewSet(viewsets.ModelViewSet):
    serializer_class = FuelIssueSerializer

    def get_queryset(self):
        qs = FuelIssue.objects.select_related(
            "sheet", "waybill", "waybill__car", "waybill__driver", "fuel_type"
        ).order_by("pk")
        sheet_id = self.request.query_params.get("sheet")
        if sheet_id:
            qs = qs.filter(sheet_id=sheet_id)
        return qs


# Возвращает водителей, заправлявшихся в те же дни, что и указанный водитель.
class SameDayDriverListView(ListAPIView):
    serializer_class = DriverSummarySerializer

    # Проверяет идентификатор водителя из URL и загружает совпадения по датам.
    def get_queryset(self):
        driver = get_object_or_404(Driver, pk=self.kwargs["driver_id"])
        return drivers_refueled_on_same_days(driver.pk)


# Проверяет параметры периода. При ошибке DRF возвращает HTTP 400.
def get_date_range(request):
    serializer = DateRangeSerializer(data=request.query_params)
    serializer.is_valid(raise_exception=True)
    return serializer.validated_data


# Возвращает итоги выдачи топлива по путевым листам за период.
class FuelByWaybillView(ListAPIView):
    serializer_class = WaybillFuelTotalsSerializer

    # Выполняет агрегацию по путевым листам на основе проверенных дат.
    def get_queryset(self):
        return fuel_totals_by_waybill(**get_date_range(self.request))


# Возвращает итоги выдачи топлива по видам ГСМ за период.
class FuelByTypeView(ListAPIView):
    serializer_class = FuelTypeTotalsSerializer

    # Выполняет агрегацию по видам ГСМ на основе проверенных дат.
    def get_queryset(self):
        return fuel_totals_by_type(**get_date_range(self.request))


# Возвращает историю заправок и общий расход по одному водителю.
class DriverRefuelingHistoryView(APIView):
    # Загружает водителя по идентификатору, формирует историю и сериализует ответ.
    def get(self, request, driver_id):
        driver = get_object_or_404(Driver, pk=driver_id)
        history = driver_refueling_history(driver.pk)
        return Response(DriverRefuelingHistorySerializer(history).data)


# Отдаёт сводный отчёт о выдаче ГСМ за выбранный период.
class FuelDistributionReportView(APIView):
    # Проверяет даты запроса и передаёт рассчитанный отчёт в сериализатор.
    def get(self, request):
        report = fuel_distribution_report(**get_date_range(request))
        return Response(FuelDistributionReportSerializer(report).data)


# Обрабатывает получение списка видов ГСМ и создание новой позиции.
class FuelTypeListCreateView(ListCreateAPIView):
    queryset = FuelType.objects.order_by("name")
    serializer_class = FuelTypeSerializer


# Просмотр, редактирование и удаление вида ГСМ.
class FuelTypeDetailView(ProtectedDeleteMixin, RetrieveUpdateDestroyAPIView):
    queryset = FuelType.objects.order_by("name")
    serializer_class = FuelTypeSerializer
    protected_message = "Нельзя удалить вид ГСМ, по которому уже оформлены выдачи."


# Возвращает список путевых листов с данными водителей и позволяет создавать новые.
class WaybillListView(ListCreateAPIView):
    queryset = (
        Waybill.objects.select_related("car", "driver", "shipper", "consignee")
        .order_by("-issue_date", "-pk")
    )

    def get_serializer_class(self):
        if self.request.method == "POST":
            return WaybillSerializer
        return WaybillWithDriverSerializer


# Возвращает список путевых листов, предварительно загружая их выдачи ГСМ.
class WaybillWithFuelListView(ListAPIView):
    queryset = (
        Waybill.objects.select_related("car", "driver", "shipper", "consignee")
        .prefetch_related(
            Prefetch(
                "fuel_issues",
                queryset=FuelIssue.objects.select_related("fuel_type", "sheet").order_by("pk"),
            )
        )
        .order_by("-issue_date", "-pk")
    )
    serializer_class = WaybillWithFuelSerializer


# Обрабатывает получение, обновление и удаление одного путевого листа.
class WaybillDetailView(ProtectedDeleteMixin, RetrieveUpdateDestroyAPIView):
    queryset = WaybillWithFuelListView.queryset
    protected_message = "Нельзя удалить путевой лист со связанными выдачами ГСМ."

    def get_serializer_class(self):
        if self.request.method in ("PUT", "PATCH"):
            return WaybillSerializer
        return WaybillDetailSerializer