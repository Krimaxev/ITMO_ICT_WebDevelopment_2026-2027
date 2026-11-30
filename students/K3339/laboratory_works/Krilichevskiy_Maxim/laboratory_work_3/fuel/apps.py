from django.apps import AppConfig


# Регистрирует приложение учёта топлива и задаёт тип автоматически созданных ключей.
class FuelConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'fuel'
