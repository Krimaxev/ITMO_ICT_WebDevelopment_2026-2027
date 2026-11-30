from django.db import models

from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError

# Автобаза, к которой относятся гаражи, автомобили и водители.
class AutoBase(models.Model):
    autobase_id = models.AutoField(primary_key=True)
    code = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=100)
    address = models.CharField(max_length=255)

    # Возвращает название автобазы для отображения в Django.
    def __str__(self):
        return self.name


# Гараж автобазы, где оформляют раздаточные ведомости.
class Garage(models.Model):
    garage_id = models.AutoField(primary_key=True)
    autobase = models.ForeignKey(
        AutoBase,
        on_delete=models.PROTECT,
        related_name="garages",
    )
    name = models.CharField(max_length=100)
    address = models.CharField(max_length=255)

    # Возвращает название гаража.
    def __str__(self):
        return self.name


# Автомобиль автобазы с уникальным регистрационным номером.
class Car(models.Model):
    car_id = models.AutoField(primary_key=True)
    autobase = models.ForeignKey(
        AutoBase,
        on_delete=models.PROTECT,
        related_name="cars",
    )
    reg_number = models.CharField(max_length=15, unique=True)
    brand = models.CharField(max_length=50)

    # Показывает марку и регистрационный номер автомобиля.
    def __str__(self):
        return f"{self.brand} ({self.reg_number})"


# Водитель автобазы. Его поездки хранятся в путевых листах.
class Driver(models.Model):
    driver_id = models.AutoField(primary_key=True)
    autobase = models.ForeignKey(
        AutoBase,
        on_delete=models.PROTECT,
        related_name="drivers",
    )
    last_name = models.CharField(max_length=50)
    first_name = models.CharField(max_length=50)
    patronymic = models.CharField(max_length=50, blank=True)

    # Показывает фамилию и имя водителя.
    def __str__(self):
        return f"{self.last_name} {self.first_name}"


# Сотрудник гаража. При наличии учётной записи Django связывается с ней.
class Employee(models.Model):
    employee_id = models.AutoField(primary_key=True)
    garage = models.ForeignKey(
        Garage,
        on_delete=models.PROTECT,
        related_name="employees",
    )
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="employee",
    )
    last_name = models.CharField(max_length=50)
    first_name = models.CharField(max_length=50)
    patronymic = models.CharField(max_length=50, blank=True)
    position = models.CharField(max_length=20)

    # Показывает фамилию и имя сотрудника.
    def __str__(self):
        return f"{self.last_name} {self.first_name}"


# Организация, которая может быть отправителем или получателем груза.
class Counterparty(models.Model):
    counterparty_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=150)
    address = models.CharField(max_length=255)

    # Возвращает название организации.
    def __str__(self):
        return self.name



# Путевой лист связывает автомобиль, водителя и контрагентов с данными рейса.
class Waybill(models.Model):
    waybill_id = models.AutoField(primary_key=True)
    car = models.ForeignKey(
        Car,
        on_delete=models.PROTECT,
        related_name="waybills",
    )
    driver = models.ForeignKey(
        Driver,
        on_delete=models.PROTECT,
        related_name="waybills",
    )
    shipper = models.ForeignKey(
        Counterparty,
        on_delete=models.PROTECT,
        related_name="shipped_waybills",
    )
    consignee = models.ForeignKey(
        Counterparty,
        on_delete=models.PROTECT,
        related_name="received_waybills",
    )

    number = models.CharField(max_length=30, unique=True)
    issue_date = models.DateField()
    loading_point = models.CharField(max_length=255)
    unloading_point = models.CharField(max_length=255)
    total_mileage = models.DecimalField(max_digits=10, decimal_places=2)
    loaded_mileage = models.DecimalField(max_digits=10, decimal_places=2)
    duty_days = models.PositiveSmallIntegerField(null=True, blank=True)
    duty_hours = models.DecimalField(
        max_digits=5, decimal_places=2, null=True, blank=True,
    )

    fuel_types = models.ManyToManyField(
        "FuelType",
        through="FuelIssue",
        related_name="waybills",
    )

    # Ограничения базы данных для пробега и времени дежурства.
    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=(
                        models.Q(loaded_mileage__gte=0)
                        & models.Q(loaded_mileage__lte=models.F("total_mileage"))
                ),
                name="fuel_waybill_valid_mileage",
            ),
            models.CheckConstraint(
                condition=(
                        models.Q(duty_days__isnull=False)
                        | models.Q(duty_hours__isnull=False)
                ),
                name="fuel_waybill_duty_time_present",
            ),
            models.CheckConstraint(
                condition=(
                        models.Q(duty_hours__isnull=True)
                        | models.Q(duty_hours__gte=0)
                ),
                name="fuel_waybill_nonnegative_duty_hours",
            ),
        ]

    # Возвращает уникальный номер путевого листа.
    def __str__(self):
        return self.number


# Раздаточная ведомость гаража за указанную дату.
class DistributionSheet(models.Model):
    sheet_id = models.AutoField(primary_key=True)
    garage = models.ForeignKey(
        Garage,
        on_delete=models.PROTECT,
        related_name="distribution_sheets",
    )
    fueler = models.ForeignKey(
        Employee,
        on_delete=models.PROTECT,
        related_name="signed_sheets",
    )
    number = models.CharField(max_length=30, unique=True)
    date = models.DateField()

    # Проверяет, что ведомость подписывает заправщик того же гаража.
    def clean(self):
        super().clean()
        fueler = Employee.objects.filter(pk=self.fueler_id).first()
        if fueler and (fueler.garage_id != self.garage_id or fueler.position != "заправщик"):
            raise ValidationError({
                "fueler": "Ведомость должен подписывать заправщик этого гаража.",
            })

    # Возвращает номер раздаточной ведомости.
    def __str__(self):
        return self.number


# Позиция справочника ГСМ с категорией и текущей ценой за литр.
class FuelType(models.Model):
    fuel_type_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=50, unique=True)
    category = models.CharField(max_length=20)
    price_per_liter = models.DecimalField(max_digits=10, decimal_places=2)

    # Запрещает отрицательную цену на уровне базы данных.
    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(price_per_liter__gte=0),
                name="fuel_type_nonnegative_price",
            ),
        ]

    # Возвращает название вида ГСМ.
    def __str__(self):
        return self.name


# Строка выдачи ГСМ по ведомости и путевому листу с ценой на момент выдачи.
class FuelIssue(models.Model):
    issue_id = models.AutoField(primary_key=True)
    sheet = models.ForeignKey(
        DistributionSheet, on_delete=models.PROTECT, related_name="issues",
    )
    waybill = models.ForeignKey(
        Waybill, on_delete=models.PROTECT, related_name="fuel_issues",
    )
    fuel_type = models.ForeignKey(
        FuelType, on_delete=models.PROTECT, related_name="issues",
    )
    liters = models.DecimalField(max_digits=10, decimal_places=2)
    kilograms = models.DecimalField(max_digits=10, decimal_places=2)
    price_per_liter = models.DecimalField(max_digits=10, decimal_places=2)

    # Не допускает отрицательного количества ГСМ или отрицательной цены.
    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=(
                        models.Q(liters__gte=0)
                        & models.Q(kilograms__gte=0)
                        & models.Q(price_per_liter__gte=0)
                ),
                name="fuel_issue_nonnegative_values",
            ),
        ]

    # Проверяет, что автомобиль путевого листа и гараж ведомости принадлежат одной автобазе.
    def clean(self):
        super().clean()
        sheet_base_id = (
            DistributionSheet.objects.filter(pk=self.sheet_id)
            .values_list("garage__autobase_id", flat=True)
            .first()
        )
        car_base_id = (
            Waybill.objects.filter(pk=self.waybill_id)
            .values_list("car__autobase_id", flat=True)
            .first()
        )
        if (
                sheet_base_id is not None
                and car_base_id is not None
                and sheet_base_id != car_base_id
        ):
            raise ValidationError({
                "waybill": "Автомобиль и гараж ведомости должны быть на одной автобазе.",
            })
