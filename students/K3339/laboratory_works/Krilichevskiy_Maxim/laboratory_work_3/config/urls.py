"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import include, path
from rest_framework.routers import DefaultRouter
from fuel.views import (
    AutoBaseDetailView,
    AutoBaseListView,
    CarViewSet,
    CounterpartyViewSet,
    DistributionSheetViewSet,
    DriverRefuelingHistoryView,
    DriverViewSet,
    EmployeeViewSet,
    FuelByTypeView,
    FuelByWaybillView,
    FuelDistributionReportView,
    FuelIssueViewSet,
    FuelTypeDetailView,
    FuelTypeListCreateView,
    GarageViewSet,
    SameDayDriverListView,
    WaybillDetailView,
    WaybillListView,
    WaybillWithFuelListView,
)

router = DefaultRouter()
router.register("garages", GarageViewSet, basename="garage")
router.register("cars", CarViewSet, basename="car")
router.register("drivers", DriverViewSet, basename="driver")
router.register("employees", EmployeeViewSet, basename="employee")
router.register("counterparties", CounterpartyViewSet, basename="counterparty")
router.register("distribution-sheets", DistributionSheetViewSet, basename="distribution-sheet")
router.register("fuel-issues", FuelIssueViewSet, basename="fuel-issue")

urlpatterns = [
    path('admin/', admin.site.urls),
    path("api/autobases/", AutoBaseListView.as_view(), name="autobase-list"),
    path("api/autobases/<int:pk>/", AutoBaseDetailView.as_view(), name="autobase-detail"),
    path("api/drivers/<int:driver_id>/same-day-refuelings/", SameDayDriverListView.as_view(), name="same-day-driver-list"),
    path("api/fuel/by-waybill/", FuelByWaybillView.as_view(), name="fuel-by-waybill"),
    path("api/fuel/by-type/", FuelByTypeView.as_view(), name="fuel-by-type"),
    path("api/drivers/<int:driver_id>/refuelings/", DriverRefuelingHistoryView.as_view(), name="driver-refueling-history"),
    path("api/reports/fuel-distribution/", FuelDistributionReportView.as_view(), name="fuel-distribution-report"),
    path("api/auth/", include("djoser.urls")),
    path("api/auth/", include("djoser.urls.authtoken")),
    path("api/fuel-types/", FuelTypeListCreateView.as_view(), name="fuel-type-list-create"),
    path("api/fuel-types/<int:pk>/", FuelTypeDetailView.as_view(), name="fuel-type-detail"),
    path("api/waybills/", WaybillListView.as_view(), name="waybill-list"),
    path("api/waybills/with-fuel/", WaybillWithFuelListView.as_view(), name="waybill-with-fuel-list"),
    path("api/waybills/<int:pk>/", WaybillDetailView.as_view(), name="waybill-detail"),
    path("api/", include(router.urls)),
]
