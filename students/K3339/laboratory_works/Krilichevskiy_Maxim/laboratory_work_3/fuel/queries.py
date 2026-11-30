from django.db.models import Sum

from .models import Driver, FuelIssue
from django.db.models import Count, F, Sum
from .models import DistributionSheet


# Находит других водителей, у которых есть заправки в те же даты.
def drivers_refueled_on_same_days(driver_id):
    refueling_dates = FuelIssue.objects.filter(
        waybill__driver_id=driver_id,
    ).values("sheet__date")

    return (
        Driver.objects.filter(
            waybills__fuel_issues__sheet__date__in=refueling_dates,
        )
        .exclude(pk=driver_id)
        .distinct()
        .order_by("last_name", "first_name", "pk")
    )


# Суммирует литры и килограммы по путевым листам за выбранный период.
def fuel_totals_by_waybill(start_date, end_date):
    return (
        FuelIssue.objects.filter(sheet__date__range=(start_date, end_date))
        .values("waybill_id", "waybill__number")
        .annotate(
            total_liters=Sum("liters"),
            total_kilograms=Sum("kilograms"),
        )
        .order_by("waybill__number")
    )


# Суммирует литры и килограммы по видам ГСМ за выбранный период.
def fuel_totals_by_type(start_date, end_date):
    return (
        FuelIssue.objects.filter(sheet__date__range=(start_date, end_date))
        .values("fuel_type_id", "fuel_type__name")
        .annotate(
            total_liters=Sum("liters"),
            total_kilograms=Sum("kilograms"),
        )
        .order_by("fuel_type__name")
    )


# Формирует список выдач водителю и общий итог по литрам и килограммам.
def driver_refueling_history(driver_id):
    issues = FuelIssue.objects.filter(waybill__driver_id=driver_id)

    return {
        "issues": issues.order_by("sheet__date", "pk").values(
            "sheet__date",
            "waybill__number",
            "fuel_type__name",
            "liters",
            "kilograms",
        ),
        "totals": issues.aggregate(
            total_liters=Sum("liters", default=0),
            total_kilograms=Sum("kilograms", default=0),
        ),
    }


# Собирает итоги по ведомостям, автобазам и предприятию за выбранный период.
def fuel_distribution_report(start_date, end_date):
    sheets = DistributionSheet.objects.filter(
        date__range=(start_date, end_date),
    )
    issues = FuelIssue.objects.filter(sheet__in=sheets)
    base_code = "sheet__garage__autobase__code"

    totals = {
        "total_liters": Sum("liters", default=0),
        "total_kilograms": Sum("kilograms", default=0),
        "total_cost": Sum(F("liters") * F("price_per_liter"), default=0),
    }

    return {
        "sheets": list(
            sheets.values("garage__autobase__code", "number", "date")
            .annotate(car_count=Count("issues__waybill__car", distinct=True))
            .order_by("garage__autobase__code", "date", "number")
        ),
        "fuel_by_sheet": list(
            issues.values(base_code, "sheet__number", "fuel_type__name")
            .annotate(**totals)
            .order_by(base_code, "sheet__number", "fuel_type__name")
        ),
        "fuel_by_autobase": list(
            issues.values(base_code, "fuel_type__name")
            .annotate(**totals)
            .order_by(base_code, "fuel_type__name")
        ),
        "autobase_totals": list(
            issues.values(base_code)
            .annotate(**totals)
            .order_by(base_code)
        ),
        "enterprise_totals": issues.aggregate(**totals),
    }