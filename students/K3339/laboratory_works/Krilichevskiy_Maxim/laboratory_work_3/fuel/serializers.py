from django.contrib.auth import get_user_model
from rest_framework import serializers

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

User = get_user_model()


# Профиль текущего пользователя для Djoser (/api/auth/users/me/).
class CurrentUserSerializer(serializers.ModelSerializer):
    employee_id = serializers.SerializerMethodField()
    employee_position = serializers.SerializerMethodField()
    garage_id = serializers.SerializerMethodField()
    garage_name = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = (
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "employee_id",
            "employee_position",
            "garage_id",
            "garage_name",
        )
        read_only_fields = ("id", "username")

    def get_employee_id(self, obj):
        emp = getattr(obj, "employee", None)
        return emp.employee_id if emp else None

    def get_employee_position(self, obj):
        emp = getattr(obj, "employee", None)
        return emp.position if emp else None

    def get_garage_id(self, obj):
        emp = getattr(obj, "employee", None)
        return emp.garage_id if emp else None

    def get_garage_name(self, obj):
        emp = getattr(obj, "employee", None)
        return emp.garage.name if emp else None


# Передаёт код и название автобазы вместе с числом её автомобилей.
class AutoBaseSummarySerializer(serializers.ModelSerializer):
    car_count = serializers.IntegerField(read_only=True)
    garage_count = serializers.IntegerField(read_only=True)
    driver_count = serializers.IntegerField(read_only=True)

    # Задаёт модель автобазы и поля краткого ответа.
    class Meta:
        model = AutoBase
        fields = (
            "autobase_id",
            "code",
            "name",
            "address",
            "car_count",
            "garage_count",
            "driver_count",
        )


# Гараж автобазы.
class GarageSerializer(serializers.ModelSerializer):
    autobase_name = serializers.CharField(source="autobase.name", read_only=True)

    class Meta:
        model = Garage
        fields = ("garage_id", "autobase", "autobase_name", "name", "address")


# Автомобиль автобазы.
class CarSerializer(serializers.ModelSerializer):
    autobase_name = serializers.CharField(source="autobase.name", read_only=True)

    class Meta:
        model = Car
        fields = ("car_id", "autobase", "autobase_name", "reg_number", "brand")


# Полный сериализатор водителя автобазы.
class DriverSerializer(serializers.ModelSerializer):
    autobase_name = serializers.CharField(source="autobase.name", read_only=True)

    class Meta:
        model = Driver
        fields = (
            "driver_id",
            "autobase",
            "autobase_name",
            "last_name",
            "first_name",
            "patronymic",
        )


# Детальная карточка автобазы: гаражи, автомобили и водители.
class AutoBaseDetailSerializer(serializers.ModelSerializer):
    garages = GarageSerializer(many=True, read_only=True)
    cars = CarSerializer(many=True, read_only=True)
    drivers = DriverSerializer(many=True, read_only=True)

    class Meta:
        model = AutoBase
        fields = (
            "autobase_id",
            "code",
            "name",
            "address",
            "garages",
            "cars",
            "drivers",
        )


# Сотрудник гаража (в т.ч. заправщик).
class EmployeeSerializer(serializers.ModelSerializer):
    garage_name = serializers.CharField(source="garage.name", read_only=True)
    autobase_id = serializers.IntegerField(source="garage.autobase_id", read_only=True)
    autobase_name = serializers.CharField(source="garage.autobase.name", read_only=True)
    username = serializers.CharField(source="user.username", read_only=True, default=None)

    class Meta:
        model = Employee
        fields = (
            "employee_id",
            "garage",
            "garage_name",
            "autobase_id",
            "autobase_name",
            "user",
            "username",
            "last_name",
            "first_name",
            "patronymic",
            "position",
        )


# Контрагент (грузоотправитель / грузополучатель).
class CounterpartySerializer(serializers.ModelSerializer):
    class Meta:
        model = Counterparty
        fields = ("counterparty_id", "name", "address")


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


# Задаёт общий набор полей путевого листа (с проверками пробега и дежурства).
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

    def validate(self, attrs):
        total = attrs.get(
            "total_mileage",
            self.instance.total_mileage if self.instance else None,
        )
        loaded = attrs.get(
            "loaded_mileage",
            self.instance.loaded_mileage if self.instance else None,
        )
        if loaded is not None and loaded < 0:
            raise serializers.ValidationError({
                "loaded_mileage": "Пробег с грузом не может быть отрицательным.",
            })
        if total is not None and loaded is not None and loaded > total:
            raise serializers.ValidationError({
                "loaded_mileage": "Пробег с грузом не может превышать общий пробег.",
            })

        duty_days = attrs.get(
            "duty_days",
            self.instance.duty_days if self.instance else None,
        )
        duty_hours = attrs.get(
            "duty_hours",
            self.instance.duty_hours if self.instance else None,
        )
        if duty_days is None and duty_hours is None:
            raise serializers.ValidationError({
                "duty_days": "Укажите количество дней или часов в наряде.",
            })
        if duty_hours is not None and duty_hours < 0:
            raise serializers.ValidationError({
                "duty_hours": "Часы в наряде не могут быть отрицательными.",
            })
        return attrs


# Показывает ФИО водителя и читаемые названия связанных сущностей.
class WaybillWithDriverSerializer(WaybillSerializer):
    driver = DriverSummarySerializer(read_only=True)
    car_display = serializers.CharField(source="car.__str__", read_only=True)
    car_autobase_id = serializers.IntegerField(source="car.autobase_id", read_only=True)
    shipper_name = serializers.CharField(source="shipper.name", read_only=True)
    consignee_name = serializers.CharField(source="consignee.name", read_only=True)

    class Meta(WaybillSerializer.Meta):
        fields = WaybillSerializer.Meta.fields + (
            "car_display",
            "car_autobase_id",
            "shipper_name",
            "consignee_name",
        )


# Форматирует выдачу ГСМ, вложенную в ответ о путевом листе.
class WaybillFuelIssueSerializer(serializers.ModelSerializer):
    fuel_type_name = serializers.CharField(source="fuel_type.name", read_only=True)
    sheet_number = serializers.CharField(source="sheet.number", read_only=True)
    sheet_date = serializers.DateField(source="sheet.date", read_only=True)

    # Выбирает название ГСМ, количество и цену за литр для строки выдачи.
    class Meta:
        model = FuelIssue
        fields = (
            "issue_id",
            "sheet",
            "sheet_number",
            "sheet_date",
            "fuel_type",
            "fuel_type_name",
            "liters",
            "kilograms",
            "price_per_liter",
        )


# Возвращает путевой лист вместе со списком выдач топлива.
class WaybillWithFuelSerializer(WaybillWithDriverSerializer):
    fuel_issues = WaybillFuelIssueSerializer(many=True, read_only=True)

    # Расширяет базовый список полей вложенными выдачами.
    class Meta(WaybillWithDriverSerializer.Meta):
        fields = WaybillWithDriverSerializer.Meta.fields + ("fuel_issues",)


# Используется для получения и обновления отдельного путевого листа.
class WaybillDetailSerializer(WaybillWithFuelSerializer):
    pass


# Позиция раздаточной ведомости (выдача ГСМ).
class FuelIssueSerializer(serializers.ModelSerializer):
    waybill_number = serializers.CharField(source="waybill.number", read_only=True)
    car_display = serializers.CharField(source="waybill.car.__str__", read_only=True)
    driver_name = serializers.CharField(source="waybill.driver.__str__", read_only=True)
    fuel_type_name = serializers.CharField(source="fuel_type.name", read_only=True)
    price_per_liter = serializers.DecimalField(
        max_digits=10, decimal_places=2, required=False,
    )

    class Meta:
        model = FuelIssue
        fields = (
            "issue_id",
            "sheet",
            "waybill",
            "waybill_number",
            "car_display",
            "driver_name",
            "fuel_type",
            "fuel_type_name",
            "liters",
            "kilograms",
            "price_per_liter",
        )

    def validate(self, attrs):
        sheet = attrs.get("sheet", self.instance.sheet if self.instance else None)
        waybill = attrs.get("waybill", self.instance.waybill if self.instance else None)
        fuel_type = attrs.get("fuel_type", self.instance.fuel_type if self.instance else None)
        liters = attrs.get("liters", self.instance.liters if self.instance else None)
        kilograms = attrs.get("kilograms", self.instance.kilograms if self.instance else None)

        if "price_per_liter" not in attrs and fuel_type is not None and self.instance is None:
            attrs["price_per_liter"] = fuel_type.price_per_liter

        price = attrs.get(
            "price_per_liter",
            self.instance.price_per_liter if self.instance else None,
        )

        if liters is not None and liters < 0:
            raise serializers.ValidationError({"liters": "Литры не могут быть отрицательными."})
        if kilograms is not None and kilograms < 0:
            raise serializers.ValidationError({"kilograms": "Килограммы не могут быть отрицательными."})
        if price is not None and price < 0:
            raise serializers.ValidationError({"price_per_liter": "Цена не может быть отрицательной."})

        if sheet and waybill and sheet.garage.autobase_id != waybill.car.autobase_id:
            raise serializers.ValidationError({
                "waybill": "Автомобиль путевого листа и гараж ведомости должны принадлежать одной автобазе.",
            })
        return attrs


# Раздаточная ведомость гаража с вложенными позициями выдачи.
class DistributionSheetSerializer(serializers.ModelSerializer):
    garage_name = serializers.CharField(source="garage.name", read_only=True)
    autobase_id = serializers.IntegerField(source="garage.autobase_id", read_only=True)
    autobase_name = serializers.CharField(source="garage.autobase.name", read_only=True)
    fueler_name = serializers.CharField(source="fueler.__str__", read_only=True)
    issues = FuelIssueSerializer(many=True, read_only=True)

    class Meta:
        model = DistributionSheet
        fields = (
            "sheet_id",
            "number",
            "date",
            "garage",
            "garage_name",
            "autobase_id",
            "autobase_name",
            "fueler",
            "fueler_name",
            "issues",
        )

    def validate(self, attrs):
        garage = attrs.get("garage", self.instance.garage if self.instance else None)
        fueler = attrs.get("fueler", self.instance.fueler if self.instance else None)
        if garage and fueler:
            if fueler.garage_id != garage.garage_id or fueler.position.lower() != "заправщик":
                raise serializers.ValidationError({
                    "fueler": "Ведомость должен подписывать заправщик того же гаража (должность «заправщик»).",
                })
        return attrs