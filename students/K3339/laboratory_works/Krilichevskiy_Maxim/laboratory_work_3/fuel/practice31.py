from datetime import date
from decimal import Decimal

from django.db import transaction
from django.db.models import Count, Max, Min

from fuel.models import AutoBase, Car, Driver, Waybill


driver_names = [
    ("Крылов", "Олег"),
    ("Смирнова", "Анна"),
    ("Волков", "Олег"),
    ("Орлова", "Мария"),
    ("Зайцев", "Илья"),
    ("Морозов", "Павел"),
]
brands = ["ГАЗ", "Toyota", "КАМАЗ", "Toyota", "УАЗ"]
car_indices_by_driver = [(0, 1), (1,), (2, 3, 4), (3,), (4,), (0,)]

with transaction.atomic():
    example = Waybill.objects.get(number="ПЛ-001")
    base, _ = AutoBase.objects.get_or_create(
        code="AB-31",
        defaults={"name": "Учебная автобаза 3.1", "address": "Санкт-Петербург"},
    )

    cars = []
    for index, brand in enumerate(brands, start=1):
        car, _ = Car.objects.get_or_create(
            reg_number=f"У31{index}УУ178",
            defaults={"autobase": base, "brand": brand},
        )
        cars.append(car)

    for index, (last_name, first_name) in enumerate(driver_names, start=1):
        driver, _ = Driver.objects.get_or_create(
            autobase=base, last_name=last_name, first_name=first_name,
        )
        for trip_index, car_index in enumerate(car_indices_by_driver[index - 1], start=1):
            Waybill.objects.get_or_create(
                number=f"П31-{index}-{trip_index}",
                defaults={
                    "driver": driver,
                    "car": cars[car_index],
                    "shipper": example.shipper,
                    "consignee": example.consignee,
                    "issue_date": date(2026, 11, 10 + index + trip_index),
                    "loading_point": "Санкт-Петербург",
                    "unloading_point": "Пушкин",
                    "total_mileage": Decimal("60.00"),
                    "loaded_mileage": Decimal("35.00"),
                    "duty_hours": Decimal("2.50"),
                },
            )

print("Автомобилей:", base.cars.count())
print("Водителей:", base.drivers.count())
print("Путевых листов:", Waybill.objects.filter(driver__autobase=base).count())
print(list(
    base.drivers.annotate(car_count=Count("waybills__car", distinct=True))
    .order_by("pk")
    .values_list("last_name", "car_count")
))

waybills = Waybill.objects.filter(driver__autobase=base)

print("\nЗадание 2. Выборки")

print("1. Номера Toyota:", list(
    base.cars.filter(brand="Toyota").order_by("reg_number")
    .values_list("reg_number", flat=True)
))

print("2. Водители по имени Олег:", list(
    base.drivers.filter(first_name="Олег").order_by("last_name")
    .values_list("last_name", flat=True)
))

driver_id = base.drivers.get(first_name="Олег", last_name="Крылов").pk
first_waybill = waybills.filter(driver_id=driver_id).order_by("issue_date", "pk").first()
print("3. Первый путевой лист Крылова:", first_waybill.number)

print("4. Водители, ездившие на ГАЗ:", list(
    base.drivers.filter(waybills__car__brand="ГАЗ")
    .order_by("last_name").values_list("last_name", flat=True).distinct()
))

print("5. Водители с путевыми листами за 2026 год:", list(
    base.drivers.filter(waybills__issue_date__year=2026)
    .order_by("last_name").values_list("last_name", flat=True).distinct()
))

print("\nЗадание 3. Агрегации")

print("1. Самая ранняя дата выдачи путевого листа:",
      waybills.aggregate(earliest=Min("issue_date"))["earliest"])

print("2. Последняя дата выдачи путевого листа для Toyota:",
      waybills.filter(car__brand="Toyota")
      .aggregate(latest=Max("issue_date"))["latest"])

print("3. Разные автомобили по водителям:", list(
    base.drivers.annotate(car_count=Count("waybills__car", distinct=True))
    .order_by("last_name").values_list("last_name", "car_count")
))

print("4. Количество автомобилей по маркам:", list(
    base.cars.values("brand").annotate(car_count=Count("pk"))
    .order_by("brand").values_list("brand", "car_count")
))

print("5. Водители по дате первого путевого листа:", list(
    base.drivers.annotate(first_trip_date=Min("waybills__issue_date"))
    .order_by("first_trip_date", "last_name")
    .values_list("last_name", "first_trip_date")
))