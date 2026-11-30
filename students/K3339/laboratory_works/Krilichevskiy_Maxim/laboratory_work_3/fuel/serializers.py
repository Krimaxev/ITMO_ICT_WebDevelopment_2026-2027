from rest_framework import serializers

from .models import AutoBase, Driver, FuelType, FuelIssue, Waybill


# Передаёт код и название автобазы вместе с числом её автомобилей.
class AutoBaseSummarySerializer(serializers.ModelSerializer):
    car_count = serializers.IntegerField(read_only=True)

    # Задаёт модель автобазы и поля краткого ответа.
    class Meta:
        model = AutoBase
        fields = ("code", "name", "car_count")


# Передаёт идентификатор и ФИО водителя.
class DriverSummarySerializer(serializers.ModelSerializer):
    # Выбирает поля водителя, доступные в кратком представлении.
    class Meta:
        model = Driver
        fields = ("driver_id", "last_name", "first_name", "patronymic")


# Преобразует параметры дат запроса в объекты даты.
class DateRangeSerializer(serializers.Serializer):
    start_date = serializers.DateField()
    end_date = serializers.DateField()

    # Отклоняет диапазон, в котором дата окончания раньше даты начала.
    def validate(self, attrs):
        if attrs["start_date"] > attrs["end_date"]:
            raise serializers.ValidationError({
                "end_date": "Дата окончания должна быть не раньше даты начала.",
            })
        return attrs


# Задаёт общий формат итогов в литрах и килограммах.
class FuelTotalsSerializer(serializers.Serializer):
    total_liters = serializers.DecimalField(max_digits=20, decimal_places=2)
    total_kilograms = serializers.DecimalField(max_digits=20, decimal_places=2)


# Добавляет к количественным итогам номер путевого листа.
class WaybillFuelTotalsSerializer(FuelTotalsSerializer):
    waybill_number = serializers.CharField(source="waybill__number")


# Добавляет к количественным итогам название вида ГСМ.
class FuelTypeTotalsSerializer(FuelTotalsSerializer):
    fuel_type = serializers.CharField(source="fuel_type__name")


# Описывает одну заправку в истории водителя.
class RefuelingIssueSerializer(serializers.Serializer):
    date = serializers.DateField(source="sheet__date")
    waybill_number = serializers.CharField(source="waybill__number")
    fuel_type = serializers.CharField(source="fuel_type__name")
    liters = serializers.DecimalField(max_digits=10, decimal_places=2)
    kilograms = serializers.DecimalField(max_digits=10, decimal_places=2)


# Объединяет список заправок водителя и итоговое количество топлива.
class DriverRefuelingHistorySerializer(serializers.Serializer):
    issues = RefuelingIssueSerializer(many=True)
    totals = FuelTotalsSerializer()


# Добавляет стоимость к суммарным литрам и килограммам.
class ReportTotalsSerializer(FuelTotalsSerializer):
    total_cost = serializers.DecimalField(max_digits=24, decimal_places=4)


# Описывает ведомость с датой, кодом автобазы и числом автомобилей.
class SheetSummarySerializer(serializers.Serializer):
    autobase_code = serializers.CharField(source="garage__autobase__code")
    number = serializers.CharField()
    date = serializers.DateField()
    car_count = serializers.IntegerField()


# Связывает денежные и количественные итоги с кодом автобазы.
class AutobaseReportTotalsSerializer(ReportTotalsSerializer):
    autobase_code = serializers.CharField(source="sheet__garage__autobase__code")


# Детализирует итог автобазы по виду ГСМ.
class FuelByAutobaseReportSerializer(AutobaseReportTotalsSerializer):
    fuel_type = serializers.CharField(source="fuel_type__name")


# Добавляет номер ведомости в детализацию по виду ГСМ.
class FuelBySheetReportSerializer(FuelByAutobaseReportSerializer):
    sheet_number = serializers.CharField(source="sheet__number")


# Собирает разделы отчёта о выдаче ГСМ в одном ответе.
class FuelDistributionReportSerializer(serializers.Serializer):
    sheets = SheetSummarySerializer(many=True)
    fuel_by_sheet = FuelBySheetReportSerializer(many=True)
    fuel_by_autobase = FuelByAutobaseReportSerializer(many=True)
    autobase_totals = AutobaseReportTotalsSerializer(many=True)
    enterprise_totals = ReportTotalsSerializer()


# Используется для чтения и добавления позиций справочника ГСМ.
class FuelTypeSerializer(serializers.ModelSerializer):
    # Задаёт поля, используемые при чтении и добавлении вида ГСМ.
    class Meta:
        model = FuelType
        fields = ("fuel_type_id", "name", "category", "price_per_liter")

    # Проверяет неотрицательную цену за литр перед сохранением.
    def validate_price_per_liter(self, value):
        if value < 0:
            raise serializers.ValidationError("Цена не может быть отрицательной.")
        return value


# Задаёт общий набор полей путевого листа.
class WaybillSerializer(serializers.ModelSerializer):
    # Выбирает поля модели путевого листа для сериализации.
    class Meta:
        model = Waybill
        fields = (
            "waybill_id", "number", "issue_date",
            "car", "driver", "shipper", "consignee",
            "loading_point", "unloading_point",
            "total_mileage", "loaded_mileage", "duty_days", "duty_hours",
        )


# Показывает ФИО и идентификатор водителя вложенным объектом.
class WaybillWithDriverSerializer(WaybillSerializer):
    driver = DriverSummarySerializer(read_only=True)


# Форматирует выдачу ГСМ, вложенную в ответ о путевом листе.
class WaybillFuelIssueSerializer(serializers.ModelSerializer):
    fuel_type_name = serializers.CharField(source="fuel_type.name", read_only=True)

    # Выбирает название ГСМ, количество и цену за литр для строки выдачи.
    class Meta:
        model = FuelIssue
        fields = ("fuel_type_name", "liters", "kilograms", "price_per_liter")


# Возвращает путевой лист вместе со списком выдач топлива.
class WaybillWithFuelSerializer(WaybillSerializer):
    fuel_issues = WaybillFuelIssueSerializer(many=True, read_only=True)

    # Расширяет базовый список полей вложенными выдачами.
    class Meta(WaybillSerializer.Meta):
        fields = WaybillSerializer.Meta.fields + ("fuel_issues",)


# Используется для получения и частичного обновления отдельного путевого листа.
class WaybillDetailSerializer(WaybillWithFuelSerializer):
    driver = DriverSummarySerializer(read_only=True)

    # Определяет поля, которые нельзя изменить через детальный маршрут.
    class Meta(WaybillWithFuelSerializer.Meta):
        read_only_fields = (
            "waybill_id", "number", "issue_date", "car", "shipper", "consignee",
            "total_mileage", "loaded_mileage", "duty_days", "duty_hours",
        )