from django.db.models import Count, Prefetch, ProtectedError
from django.shortcuts import get_object_or_404
from rest_framework.generics import ListAPIView, ListCreateAPIView, RetrieveUpdateDestroyAPIView
from rest_framework.views import APIView

from .models import AutoBase, Driver, FuelType, FuelIssue, Waybill
from .queries import (
    drivers_refueled_on_same_days,
    fuel_totals_by_type,
    fuel_totals_by_waybill,
    driver_refueling_history,
    fuel_distribution_report,
)
from .serializers import (
    AutoBaseSummarySerializer,
    DateRangeSerializer,
    DriverSummarySerializer,
    FuelTypeTotalsSerializer,
    WaybillFuelTotalsSerializer,
    DriverRefuelingHistorySerializer,
    FuelDistributionReportSerializer,
    FuelTypeSerializer,
    WaybillWithDriverSerializer,
    WaybillWithFuelSerializer,
    WaybillDetailSerializer
)

from rest_framework.response import Response



# Возвращает список автобаз с числом автомобилей.
class AutoBaseListView(ListAPIView):
    serializer_class = AutoBaseSummarySerializer

    # Подсчитывает автомобили по автобазам и сортирует результат по коду.
    def get_queryset(self):
        return AutoBase.objects.annotate(car_count=Count("cars")).order_by("code")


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


# Возвращает список путевых листов с данными водителей.
class WaybillListView(ListAPIView):
    queryset = Waybill.objects.select_related("driver").order_by("pk")
    serializer_class = WaybillWithDriverSerializer


# Возвращает список путевых листов, предварительно загружая их выдачи ГСМ.
class WaybillWithFuelListView(ListAPIView):
    queryset = Waybill.objects.prefetch_related(
        Prefetch(
            "fuel_issues",
            queryset=FuelIssue.objects.select_related("fuel_type").order_by("pk"),
        )
    ).order_by("pk")
    serializer_class = WaybillWithFuelSerializer


# Обрабатывает получение, частичное обновление и удаление одного путевого листа.
class WaybillDetailView(RetrieveUpdateDestroyAPIView):
    queryset = WaybillWithFuelListView.queryset.select_related("driver")
    serializer_class = WaybillDetailSerializer
    http_method_names = ["get", "patch", "delete", "head", "options"]

    # Возвращает HTTP 409, если удаление путевого листа запрещено из-за связанных выдач.
    def destroy(self, request, *args, **kwargs):
        try:
            return super().destroy(request, *args, **kwargs)
        except ProtectedError:
            return Response(
                {"detail": "Нельзя удалить путевой лист со связанными выдачами ГСМ."},
                status=409,
            )