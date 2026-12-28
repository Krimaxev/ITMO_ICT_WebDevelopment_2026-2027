# Лабораторная работа №4 — Клиентская часть на Vue.js (Вариант 17 «Учёт ГСМ»)

Клиентское SPA-приложение на **Vue 3 (Options API)**, **Vuetify 3**, **Vue Router 4** и **Axios**, работающее в связке с сервером Django REST Framework из `laboratory_work_3`.

## Дерево файлов проекта

```text
laboratory_work_4/
├── index.html                           # Единственная HTML-страница SPA с контейнером #app
├── package.json                         # Зависимости (vue, vue-router, vuetify, axios, vite) и скрипты npm
├── package-lock.json                    # Зафиксированные версии установленных npm-пакетов
├── vite.config.js                       # Конфигурация Vite: плагин Vue, алиас @ → src, порт 5173
├── .env.example                         # Пример переменной окружения с адресом Django API
├── .gitignore                           # Исключения для Git (node_modules, dist, .env и т.д.)
├── README.md                            # Описание структуры проекта и инструкция по запуску
└── src/
    ├── main.js                          # Точка входа: создаёт приложение Vue, подключает Router и Vuetify, монтирует в #app
    ├── api.js                           # Настройка Axios, автоподстановка токена Djoser (interceptor), состояние auth и парсер ошибок errorText
    ├── App.vue                          # Общая оболочка: боковое меню, верхняя панель, <router-view /> и стили печати (@media print)
    ├── router/
    │   └── index.js                     # Карта всех 11 маршрутов (URL → компонент) и защита переходов router.beforeEach
    ├── components/                      # Переиспользуемые компоненты (получают данные через props, сообщают события через emits)
    │   ├── AutobaseCard.vue             # Карточка автобазы: списки её гаражей, автомобилей и водителей
    │   ├── WaybillCard.vue              # Карточка путевого листа: детали рейса и выданные по нему ГСМ
    │   └── SheetCard.vue                # Карточка раздаточной ведомости: позиции выдачи ГСМ, добавление/удаление, итоги и печать
    └── views/                           # 11 экранов (страниц), привязанных к маршрутам в router/index.js
        ├── LoginView.vue                # Вход сотрудника по логину и паролю (POST /api/auth/token/login/)
        ├── RegisterView.vue             # Регистрация новой учётной записи (POST /api/auth/users/)
        ├── ProfileView.vue              # Просмотр/редактирование профиля, смена пароля и выход
        ├── AutobasesView.vue            # CRUD автобаз и гаражей + открытие карточки AutobaseCard
        ├── CarsView.vue                 # CRUD парка автомобилей автобаз
        ├── StaffView.vue                # Две вкладки: CRUD водителей автобаз и сотрудников гаражей (заправщиков)
        ├── ReferencesView.vue           # Две вкладки: CRUD видов ГСМ (с ценой за литр) и контрагентов
        ├── WaybillsView.vue             # Оформление, редактирование и удаление путевых листов + просмотр WaybillCard
        ├── DistributionSheetsView.vue   # Оформление раздаточных ведомостей заправщиком гаража + открытие SheetCard
        ├── QueriesView.vue              # 5 вкладок для 5 аналитических запросов варианта №17
        └── ReportView.vue               # Сводный отчёт за период по ведомостям, автобазам и предприятию + печать/PDF
```

## Связанные файлы бэкенда (`../laboratory_work_3/`)

- `config/settings.py` — подключение `django-cors-headers` (`CorsMiddleware`, `CORS_ALLOWED_ORIGINS`) и расширенный профиль Djoser (`CurrentUserSerializer`).
- `config/urls.py` — маршруты Djoser, аналитических запросов, отчёта и CRUD-роутер DRF (`DefaultRouter`).
- `fuel/serializers.py` — преобразование моделей в JSON и серверная валидация бизнес-правил (заправщик гаража, совпадение автобазы, пробег).
- `fuel/views.py` — `ModelViewSet`-ы, аналитические представления и `ProtectedDeleteMixin` (HTTP `409 Conflict` при попытке удалить связанную запись).

## Запуск

1. **Сервер Django (терминал 1):**
   ```bash
   cd ../laboratory_work_3
   source .venv/bin/activate
   python manage.py runserver
   ```
2. **Клиент Vue (терминал 2):**
   ```bash
   npm install
   npm run dev
   ```
3. Открыть в браузере: `http://localhost:5173`
