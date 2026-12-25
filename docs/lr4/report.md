# Лабораторная работа №4. Клиентская часть на Vue.js

**Дисциплина:** WEB-программирование  
**Выполнил:** Криличевский Максим, группа K3339  
**Вариант:** №17 — «Учёт ГСМ»

## Цель работы

Овладеть практическими навыками разработки одностраничного клиентского веб-приложения (SPA) средствами Vue.js и настройки его взаимодействия с серверным REST API из лабораторной работы №3.

## Используемые средства и структура проекта

Клиентская часть разработана на стеке **Vue 3**, **Vite 6**, **Vue Router 4**, **Vuetify 3** (`@mdi/font`), **Axios** и **pdfmake** (выгрузка сводного отчёта в PDF с поддержкой кириллицы). Серверная часть из ЛР3 (Django 5.2 + Django REST Framework + Djoser) дополнена поддержкой CORS (`django-cors-headers`) и CRUD-эндпоинтами для всех сущностей предметной области.

```text
students/K3339/laboratory_works/Krilichevskiy_Maxim/
└── laboratory_work_4/
    ├── index.html
    ├── package.json
    ├── vite.config.js
    ├── .env.example
    ├── .gitignore
    └── src/
        ├── main.js
        ├── App.vue
        ├── api/
        │   └── client.js
        ├── stores/
        │   └── auth.js
        ├── router/
        │   └── index.js
        └── views/
            ├── LoginView.vue
            ├── RegisterView.vue
            ├── ProfileView.vue
            ├── AutobasesView.vue
            ├── CarsView.vue
            ├── StaffView.vue
            ├── ReferencesView.vue
            ├── WaybillsView.vue
            ├── DistributionSheetsView.vue
            ├── QueriesView.vue
            └── ReportView.vue
```

## Настройка CORS и взаимодействие с API

Для работы клиентского приложения (`http://localhost:5173`) с сервером Django (`http://localhost:8000`) в `laboratory_work_3/config/settings.py` подключён пакет `django-cors-headers`:

- добавлено приложение `corsheaders` в `INSTALLED_APPS`;
- `corsheaders.middleware.CorsMiddleware` размещён первым в списке `MIDDLEWARE` (до `CommonMiddleware`);
- в `CORS_ALLOWED_ORIGINS` разрешены источники `http://localhost:5173` и `http://127.0.0.1:5173`.

На стороне клиента в `src/api/client.js` создан единый экземпляр `axios`:

- перехватчик запросов (`interceptors.request`) автоматически добавляет заголовок `Authorization: Token <токен>` из `localStorage` ко всем защищённым запросам;
- функция `extractApiError` преобразует ответы валидации DRF (в том числе ошибки `400`, `401` и `409 Conflict` при удалении связанных записей) в понятные сообщения интерфейса.

В `src/router/index.js` настроен навигационный guard `router.beforeEach`: неавторизованный пользователь при обращении к защищённым маршрутам перенаправляется на `/login`.

## Реализованные интерфейсы

| Интерфейс | Маршрут | Назначение и функциональность | Используемые эндпоинты API |
|---|---|---|---|
| **Вход** | `/login` | Вход сотрудника по логину и паролю, сохранение токена Djoser | `POST /api/auth/token/login/`, `GET /api/auth/users/me/` |
| **Регистрация** | `/register` | Создание новой учётной записи сотрудника с проверкой пароля | `POST /api/auth/users/` |
| **Профиль** | `/profile` | Просмотр и изменение имени, фамилии, email, смена пароля, выход | `GET/PATCH /api/auth/users/me/`, `POST /api/auth/users/set_password/`, `POST /api/auth/token/logout/` |
| **Автобазы и гаражи** | `/autobases` | CRUD автобаз и гаражей; в карточке автобазы — её гаражи, автомобили и водители | `GET/POST /api/autobases/`, `GET/PATCH/DELETE /api/autobases/{id}/`, `CRUD /api/garages/` |
| **Автомобили** | `/cars` | Парк автобаз с фильтром по автобазе и поиском по марке/номеру, CRUD | `CRUD /api/cars/` |
| **Персонал** | `/staff` | Две вкладки: водители автобаз и сотрудники гаражей (с фильтром «Только заправщики»), CRUD | `CRUD /api/drivers/`, `CRUD /api/employees/` |
| **Справочники** | `/references` | Две вкладки: виды ГСМ с ценой за литр и контрагенты (грузоотправители/получатели), CRUD | `CRUD /api/fuel-types/`, `CRUD /api/counterparties/` |
| **Путевые листы** | `/waybills` | Оформление, редактирование и удаление рейсов; карточка рейса с выданными видами ГСМ | `GET/POST /api/waybills/`, `GET /api/waybills/with-fuel/`, `GET/PATCH/DELETE /api/waybills/{id}/` |
| **Раздаточные ведомости** | `/sheets` | Оформление ведомости гаража заправщиком, добавление позиций выдачи по путевым листам той же автобазы, автоподстановка цены ГСМ, итоги и печать (`window.print()`) | `CRUD /api/distribution-sheets/`, `CRUD /api/fuel-issues/` |
| **Запросы** | `/queries` | Пять аналитических запросов варианта: авто по автобазам, заправки в те же дни, топливо по путевым листам за период, топливо по видам ГСМ за период, история заправок водителя | `GET /api/autobases/`, `GET /api/drivers/{id}/same-day-refuelings/`, `GET /api/fuel/by-waybill/`, `GET /api/fuel/by-type/`, `GET /api/drivers/{id}/refuelings/` |
| **Отчёт** | `/report` | Сводный отчёт за период по ведомостям каждой автобазы с количеством и стоимостью ГСМ и итогами по предприятию, печатная форма и экспорт в PDF (`pdfmake`) | `GET /api/reports/fuel-distribution/` |

## Скриншоты интерфейсов

### Автобазы и гаражи (с карточкой автобазы)

[![Автобазы и гаражи](images/autobases.png)](images/autobases.png)

### Парк автомобилей

[![Парк автомобилей](images/cars.png)](images/cars.png)

### Путевые листы и выданные ГСМ

[![Путевые листы](images/waybills.png)](images/waybills.png)

### Раздаточные ведомости

[![Раздаточные ведомости](images/sheets.png)](images/sheets.png)

### Аналитические запросы

[![Аналитические запросы](images/queries.png)](images/queries.png)

### Сводный отчёт по ГСМ и экспорт в PDF

[![Сводный отчёт по ГСМ](images/report.png)](images/report.png)

### Профиль сотрудника

[![Профиль сотрудника](images/profile.png)](images/profile.png)

## Запуск приложения

1. Запустить серверную часть из ЛР3:

```bash
cd students/K3339/laboratory_works/Krilichevskiy_Maxim/laboratory_work_3
source .venv/bin/activate
python manage.py runserver
```

2. В отдельном терминале запустить клиентскую часть ЛР4:

```bash
cd students/K3339/laboratory_works/Krilichevskiy_Maxim/laboratory_work_4
npm install
npm run dev
```

3. Открыть в браузере `http://localhost:5173`.
