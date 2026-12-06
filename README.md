# Лабораторная работа 8 - Обработка ошибок, валидация и логирование в FastAPI

## Задание 1. Подготовительный этап: создание проекта и первого коммита

Была создана новая директория для проекта, после чего в ней был инициализирован git-репозиторий командой `git init` (рис. 1). В корне проекта был создан файл `.gitignore` со стандартными исключениями для Python-проектов. Далее проект был инициализирован при помощи команды `uv init`. С использованием `uv` было создано и активировано виртуальное окружение `.venv`, а также установлены необходимые зависимости: `fastapi`, `uvicorn`, `pydantic`, `pydantic-settings` и `loguru` (рис. 1).

<p align="center">
  <a href="images/01.png"><img src="images/01.png" alt="Рис. 1. Подготовительный этап" width="720"></a><br>
  <em>Рис. 1. Подготовительный этап</em>
</p>

В корне проекта была создана структура приложения: пакет `app` с файлами `__init__.py`, `config.py`, `exceptions.py`, `handlers.py`, `logging_config.py`, `main.py`, `schemas.py`, а также вложенный пакет `routers`, содержащий `__init__.py`, `users.py` и `test_routes.py` (рис. 2).

<p align="center">
  <img src="images/02.png" alt="Рис. 2. Структура проекта" width="245"><br>
  <em>Рис. 2. Структура проекта</em>
</p>

В файле `app/config.py` был описан минимальный класс настроек `Settings` на базе `BaseSettings`, задающий имя приложения, уровень и файл логирования, а также чтение параметров из файла `.env`, после чего был создан экземпляр `settings` (рис. 3).

<p align="center">
  <img src="images/03.png" alt="Рис. 3. Содержимое файла app/config.py" width="508"><br>
  <em>Рис. 3. Содержимое файла app/config.py</em>
</p>

В файле `app/main.py` было создано базовое приложение FastAPI с заголовком из настроек `settings.app_name`, подключены роутеры `users_router` и `test_router`, а также добавлен асинхронный корневой маршрут `/` (рис. 4).

<p align="center">
  <img src="images/04.png" alt="Рис. 4. Базовое приложение в файле app/main.py" width="474"><br>
  <em>Рис. 4. Базовое приложение в файле app/main.py</em>
</p>

Приложение было запущено с помощью команды `uvicorn app.main:app --reload`, после чего была открыта OpenAPI документация по адресу <http://127.0.0.1:8000/docs> и проверена доступность базового маршрута `GET /` (рис. 5).

<p align="center">
  <a href="images/05.png"><img src="images/05.png" alt="Рис. 5. Проверка работы приложения в OpenAPI документации" width="720"></a><br>
  <em>Рис. 5. Проверка работы приложения в OpenAPI документации</em>
</p>

После этого сервер был остановлен, и был сделан первый `init` коммит (рис. 6).

<p align="center">
  <a href="images/06.png"><img src="images/06.png" alt="Рис. 6. Первый коммит" width="720"></a><br>
  <em>Рис. 6. Первый коммит</em>
</p>

---

## Задание 2. Пользовательские исключения и их обработчики

В файле `app/exceptions.py` были определены два пользовательских класса исключений: `CustomExceptionA` со статусом 409 по умолчанию и `CustomExceptionB` со статусом 404 (рис. 7).

<p align="center">
  <img src="images/07.png" alt="Рис. 7. Пользовательские классы исключений" width="701"><br>
  <em>Рис. 7. Пользовательские классы исключений</em>
</p>

В файле `app/schemas.py` была описана единая Pydantic-модель ответа об ошибке `ErrorResponse`, содержащая поля `status_code`, `error_type`, `message` и опциональное поле `details` (рис. 8).

<p align="center">
  <img src="images/08.png" alt="Рис. 8. Модель ответа об ошибке ErrorResponse" width="334"><br>
  <em>Рис. 8. Модель ответа об ошибке ErrorResponse</em>
</p>

В файле `app/handlers.py` были реализованы асинхронные обработчики `custom_exception_a_handler` и `custom_exception_b_handler`, формирующие `JSONResponse` в формате `ErrorResponse` (рис. 9). После этого обработчики были зарегистрированы в приложении FastAPI в файле `app/main.py` при помощи `app.add_exception_handler` (рис. 10).

<p align="center">
  <img src="images/09.png" alt="Рис. 9. Обработчики пользовательских исключений" width="685"><br>
  <em>Рис. 9. Обработчики пользовательских исключений</em>
</p>

<p align="center">
  <img src="images/10.png" alt="Рис. 10. Регистрация обработчиков исключений" width="650"><br>
  <em>Рис. 10. Регистрация обработчиков исключений</em>
</p>

В файле `app/routers/test_routes.py` был настроен роутер с префиксом `/test` и созданы тестовые эндпоинты `GET /test/a/{value}` и `GET /test/b/{item_id}`, генерирующие соответствующие пользовательские исключения при нарушении условий (рис. 11). Роутеры `test_router` и `users_router` были экспортированы в файле `app/routers/__init__.py`.

<p align="center">
  <img src="images/11.png" alt="Рис. 11. Тестовые эндпоинты" width="568"><br>
  <em>Рис. 11. Тестовые эндпоинты</em>
</p>

Проверка работы обработчиков была выполнена в OpenAPI документации. При запросе `GET /test/a/-5` сервер вернул статус 409 и JSON-ответ с `error_type: "CustomAError"` (рис. 12). При запросе `GET /test/b/200` сервер вернул статус 404 и JSON-ответ с `error_type: "CustomBError"` (рис. 13).

<p align="center">
  <a href="images/12.png"><img src="images/12.png" alt="Рис. 12. Тестирование GET /test/a/{value}" width="720"></a><br>
  <em>Рис. 12. Тестирование GET /test/a/{value}</em>
</p>

<p align="center">
  <a href="images/13.png"><img src="images/13.png" alt="Рис. 13. Тестирование GET /test/b/{item_id}" width="720"></a><br>
  <em>Рис. 13. Тестирование GET /test/b/{item_id}</em>
</p>

После этого сервер был остановлен, и был сделан второй `feat` коммит (рис. 14).

<p align="center">
  <a href="images/14.png"><img src="images/14.png" alt="Рис. 14. Второй коммит" width="720"></a><br>
  <em>Рис. 14. Второй коммит</em>
</p>

---

## Задание 3. Логирование ошибок с Loguru

В файле `app/logging_config.py` была настроена подсистема централизованного логирования на базе `loguru`. Были объявлены списки чувствительных заголовков `SENSITIVE_HEADERS` и полей тела запроса `SENSITIVE_BODY_FIELDS`, а также реализованы функции рекурсивного маскирования `mask_sensitive_data` и `mask_headers` (рис. 15, 16). В функции `setup_logging` был настроен цветной вывод логов в консоль `stdout` и асинхронная запись ошибок уровня `ERROR` в файл `app.log` в формате JSON с ежедневной ротацией, хранением архивов в течение 7 дней и сжатием `gz` (рис. 16).

<p align="center">
  <a href="images/15.png"><img src="images/15.png" alt="Рис. 15. Константы и функция маскирования данных" width="720"></a><br>
  <em>Рис. 15. Константы и функция маскирования данных</em>
</p>

<p align="center">
  <img src="images/16.png" alt="Рис. 16. Маскирование заголовков и настройка логгера" width="673"><br>
  <em>Рис. 16. Маскирование заголовков и настройка логгера</em>
</p>

Далее в `app/logging_config.py` были добавлены асинхронная функция `get_request_body` для безопасного извлечения тела запроса с ограничением размера до 2048 байт (рис. 17) и функция `log_error`, собирающая полный контекст запроса и записывающая ошибку вместе с трассировкой стека (рис. 18).

<p align="center">
  <a href="images/17.png"><img src="images/17.png" alt="Рис. 17. Функция чтения тела запроса" width="720"></a><br>
  <em>Рис. 17. Функция чтения тела запроса</em>
</p>

<p align="center">
  <a href="images/18.png"><img src="images/18.png" alt="Рис. 18. Функция логирования ошибок с контекстом запроса" width="720"></a><br>
  <em>Рис. 18. Функция логирования ошибок с контекстом запроса</em>
</p>

Вызов `log_error` был интегрирован в существующие обработчики исключений в файле `app/handlers.py`, а также был добавлен глобальный обработчик `global_exception_handler` для перехвата всех необработанных исключений со статусом 500 и ответом в формате `ErrorResponse` (рис. 19). В файле `app/main.py` глобальный обработчик был зарегистрирован для базового класса `Exception` (рис. 20).

<p align="center">
  <a href="images/19.png"><img src="images/19.png" alt="Рис. 19. Интеграция логгера и глобальный обработчик" width="720"></a><br>
  <em>Рис. 19. Интеграция логгера и глобальный обработчик</em>
</p>

<p align="center">
  <a href="images/20.png"><img src="images/20.png" alt="Рис. 20. Регистрация глобального обработчика" width="720"></a><br>
  <em>Рис. 20. Регистрация глобального обработчика</em>
</p>

В файл `app/routers/test_routes.py` были добавлены тестовые маршруты `GET /test/boom`, вызывающий `RuntimeError`, и `POST /test/echo` для проверки записи и маскирования тела запроса при возникновении ошибки (рис. 21).

<p align="center">
  <img src="images/21.png" alt="Рис. 21. Тестовые маршруты для проверки логирования" width="452"><br>
  <em>Рис. 21. Тестовые маршруты для проверки логирования</em>
</p>

При тестировании маршрута `GET /test/boom` сервер вернул ответ со статусом 500, а в файле `app.log` была зафиксирована структурированная JSON-запись с полным трейсбеком и контекстом запроса (рис. 22). При отправке запроса `POST /test/echo` с телом `{"password": "secret", "data": "test"}` в поле `body` лог-файла значение `password` было заменено на `"***"` (рис. 23).

<p align="center">
  <a href="images/22.png"><img src="images/22.png" alt="Рис. 22. Проверка логирования при обращении к GET /test/boom" width="720"></a><br>
  <em>Рис. 22. Проверка логирования при обращении к GET /test/boom</em>
</p>

<p align="center">
  <a href="images/23.png"><img src="images/23.png" alt="Рис. 23. Проверка маскирования чувствительных полей" width="720"></a><br>
  <em>Рис. 23. Проверка маскирования чувствительных полей</em>
</p>

После этого сервер был остановлен, и был сделан третий `feat` коммит (рис. 24).

<p align="center">
  <a href="images/24.png"><img src="images/24.png" alt="Рис. 24. Третий коммит" width="720"></a><br>
  <em>Рис. 24. Третий коммит</em>
</p>

---

## Задание 4. Валидация данных и кастомная обработка ошибок валидации

В файле `app/schemas.py` была добавлена Pydantic-модель `UserCreate` с валидационными ограничениями для полей `username`, `age`, `email`, `password` и опционального поля `phone` (рис. 25).

<p align="center">
  <img src="images/25.png" alt="Рис. 25. Модель пользователя UserCreate" width="495"><br>
  <em>Рис. 25. Модель пользователя UserCreate</em>
</p>

В файле `app/handlers.py` был реализован кастомный обработчик `validation_exception_handler` для исключения `RequestValidationError`, логирующий ошибку через `log_error` и формирующий детальный список ошибок по полям в поле `details` модели `ErrorResponse` со статусом 422 (рис. 26). В файле `app/main.py` данный обработчик был подключён к приложению FastAPI (рис. 27).

<p align="center">
  <img src="images/26.png" alt="Рис. 26. Обработчик ошибок валидации" width="707"><br>
  <em>Рис. 26. Обработчик ошибок валидации</em>
</p>

<p align="center">
  <img src="images/27.png" alt="Рис. 27. Регистрация обработчика RequestValidationError" width="647"><br>
  <em>Рис. 27. Регистрация обработчика RequestValidationError</em>
</p>

В файле `app/routers/users.py` был настроен роутер с префиксом `/users` и добавлен эндпоинт `POST /users/register`, принимающий модель `UserCreate` (рис. 28).

<p align="center">
  <img src="images/28.png" alt="Рис. 28. Эндпоинт регистрации пользователя" width="477"><br>
  <em>Рис. 28. Эндпоинт регистрации пользователя</em>
</p>

Проверка работы валидации была проведена в OpenAPI документации. При отправке валидных данных сервер вернул статус 200 с именем и электронной почтой пользователя (рис. 29). При передаче некорректных значений полей сервер вернул статус 422 и структурированный JSON-ответ с перечнем всех ошибок валидации в поле `details` (рис. 30).

<p align="center">
  <a href="images/29.png"><img src="images/29.png" alt="Рис. 29. Успешный запрос на эндпоинт POST /users/register" width="720"></a><br>
  <em>Рис. 29. Успешный запрос на эндпоинт POST /users/register</em>
</p>

<p align="center">
  <a href="images/30.png"><img src="images/30.png" alt="Рис. 30. Ответ с ошибками валидации" width="720"></a><br>
  <em>Рис. 30. Ответ с ошибками валидации</em>
</p>

После этого сервер был остановлен, и был сделан четвёртый `feat` коммит (рис. 31).

<p align="center">
  <a href="images/31.png"><img src="images/31.png" alt="Рис. 31. Четвёртый коммит" width="720"></a><br>
  <em>Рис. 31. Четвёртый коммит</em>
</p>

---

## Задание 5. Problem Details для ошибок валидации (422)

В файле `app/schemas.py` для реализации стандарта RFC 9457 были добавлены модели `ValidationErrorDetail` и `ProblemDetails` (рис. 32).

<p align="center">
  <img src="images/32.png" alt="Рис. 32. Модели ValidationErrorDetail и ProblemDetails" width="513"><br>
  <em>Рис. 32. Модели ValidationErrorDetail и ProblemDetails</em>
</p>

В файле `app/handlers.py` был обновлён обработчик `validation_exception_handler`, который теперь формирует ответ на базе модели `ProblemDetails` со статусом 422 и заголовком `Content-Type: application/problem+json` (рис. 33).

<p align="center">
  <a href="images/33.png"><img src="images/33.png" alt="Рис. 33. Обновлённый обработчик validation_exception_handler" width="720"></a><br>
  <em>Рис. 33. Обновлённый обработчик validation_exception_handler</em>
</p>

В файле `app/routers/users.py` для эндпоинта `POST /users/register` через параметр `responses` была добавлена документация возможного ответа 422 с типом содержимого `application/problem+json`, схемой `ProblemDetails` и примером ответа (рис. 34).

<p align="center">
  <img src="images/34.png" alt="Рис. 34. Документирование ответа 422" width="683"><br>
  <em>Рис. 34. Документирование ответа 422</em>
</p>

Проверка в документации подтвердила, что у эндпоинта `POST /users/register` для кода 422 отображается структура ответа и пример объекта `ProblemDetails` (рис. 35).

<p align="center">
  <a href="images/35.png"><img src="images/35.png" alt="Рис. 35. Отображение ответа 422 в документации" width="720"></a><br>
  <em>Рис. 35. Отображение ответа 422 в документации</em>
</p>

После этого сервер был остановлен, и был сделан пятый `feat` коммит (рис. 36).

<p align="center">
  <a href="images/36.png"><img src="images/36.png" alt="Рис. 36. Пятый коммит" width="720"></a><br>
  <em>Рис. 36. Пятый коммит</em>
</p>

---

## Задание 6.1. Добавьте middleware для генерации и прокидывания X-Request-ID

В файле `app/main.py` был добавлен HTTP-middleware `request_id_middleware`, который для каждого входящего запроса генерирует уникальный идентификатор на базе `uuid.uuid4()`, сохраняет его в `request.state.request_id` и добавляет в заголовок ответа `X-Request-ID` (рис. 37). В файле `app/handlers.py` обработчик `global_exception_handler` был дополнен передачей `X-Request-ID` в заголовках ответа для сохранения идентификатора при необработанных ошибках уровня 500 (рис. 38). Также в `app/logging_config.py` функция `log_error` и формат консольного вывода были настроены на использование `request.state.request_id`.

<p align="center">
  <img src="images/37.png" alt="Рис. 37. Middleware для генерации X-Request-ID" width="646"><br>
  <em>Рис. 37. Middleware для генерации X-Request-ID</em>
</p>

<p align="center">
  <img src="images/38.png" alt="Рис. 38. Проброс заголовка X-Request-ID в глобальном обработчике" width="591"><br>
  <em>Рис. 38. Проброс заголовка X-Request-ID в глобальном обработчике</em>
</p>

Проверка работы механизма была выполнена на маршрутах `GET /test/a/-5` и `GET /` (рис. 39, 41). В обоих случаях в заголовках ответа присутствовал сгенерированный `x-request-id`, а при возникновении ошибки этот идентификатор фиксировался в поле `extra.request_id` в файле `app.log` (рис. 40).

<p align="center">
  <a href="images/39.png"><img src="images/39.png" alt="Рис. 39. Наличие X-Request-ID в ответе об ошибке" width="720"></a><br>
  <em>Рис. 39. Наличие X-Request-ID в ответе об ошибке</em>
</p>

<p align="center">
  <a href="images/40.png"><img src="images/40.png" alt="Рис. 40. Запись request_id в файле логов app.log" width="720"></a><br>
  <em>Рис. 40. Запись request_id в файле логов app.log</em>
</p>

<p align="center">
  <a href="images/41.png"><img src="images/41.png" alt="Рис. 41. Наличие X-Request-ID в успешном ответе" width="720"></a><br>
  <em>Рис. 41. Наличие X-Request-ID в успешном ответе</em>
</p>

После этого сервер был остановлен, и был сделан шестой `feat` коммит (рис. 42).

<p align="center">
  <a href="images/42.png"><img src="images/42.png" alt="Рис. 42. Шестой коммит" width="720"></a><br>
  <em>Рис. 42. Шестой коммит</em>
</p>

---

## Задание 6.2. Добавьте обработчик HTTPException

В файле `app/handlers.py` был реализован асинхронный обработчик `http_exception_handler` для `StarletteHTTPException`, который логирует исключение через `log_error` и возвращает ответ в едином формате `ErrorResponse` с сохранением заголовков `exc.headers` (рис. 43). В файле `app/main.py` данный обработчик был зарегистрирован в приложении FastAPI (рис. 44).

<p align="center">
  <a href="images/43.png"><img src="images/43.png" alt="Рис. 43. Обработчик http_exception_handler" width="720"></a><br>
  <em>Рис. 43. Обработчик http_exception_handler</em>
</p>

<p align="center">
  <a href="images/44.png"><img src="images/44.png" alt="Рис. 44. Регистрация обработчика HTTPException" width="720"></a><br>
  <em>Рис. 44. Регистрация обработчика HTTPException</em>
</p>

При проверке работы обработчика через браузер путём обращения к несуществующему маршруту `GET /test` сервер вернул JSON-ответ со статусом 404 в формате `ErrorResponse` (рис. 45), а в консоль сервера было выведено сообщение об ошибке вместе с `request_id` и трассировкой стека (рис. 46).

<p align="center">
  <a href="images/45.png"><img src="images/45.png" alt="Рис. 45. Ответ в формате ErrorResponse" width="720"></a><br>
  <em>Рис. 45. Ответ в формате ErrorResponse</em>
</p>

<p align="center">
  <a href="images/46.png"><img src="images/46.png" alt="Рис. 46. Лог ошибки HTTPException в консоли" width="720"></a><br>
  <em>Рис. 46. Лог ошибки HTTPException в консоли</em>
</p>

После этого сервер был остановлен, и был сделан седьмой `feat` коммит (рис. 47).

<p align="center">
  <a href="images/47.png"><img src="images/47.png" alt="Рис. 47. Седьмой коммит" width="720"></a><br>
  <em>Рис. 47. Седьмой коммит</em>
</p>

---

## Задание 6.3. Добавьте валидацию сложных паролей

В файле `app/schemas.py` в модель `UserCreate` был добавлен валидатор `validate_password_complexity` с использованием декоратора `@field_validator("password")`, проверяющий наличие в пароле хотя бы одной цифры и хотя бы одного специального символа из `string.punctuation` (рис. 48).

<p align="center">
  <img src="images/48.png" alt="Рис. 48. Валидатор сложности пароля" width="687"><br>
  <em>Рис. 48. Валидатор сложности пароля</em>
</p>

Проверка работы валидатора была выполнена на эндпоинте `POST /users/register` в OpenAPI документации. При передаче пароля `"stringst"` без цифр сервер вернул статус 422 с сообщением об отсутствии цифры в поле `body.password` (рис. 49). При передаче пароля `"stringst1"` без специальных символов была возвращена ошибка 422 с требованием спецсимвола (рис. 50). Пароль `"stringst1!"`, удовлетворяющий обоим условиям, успешно прошёл валидацию и вернул статус 200 (рис. 51).

<p align="center">
  <a href="images/49.png"><img src="images/49.png" alt="Рис. 49. Ошибка валидации при отсутствии цифры" width="720"></a><br>
  <em>Рис. 49. Ошибка валидации при отсутствии цифры</em>
</p>

<p align="center">
  <a href="images/50.png"><img src="images/50.png" alt="Рис. 50. Ошибка валидации при отсутствии спецсимвола" width="720"></a><br>
  <em>Рис. 50. Ошибка валидации при отсутствии спецсимвола</em>
</p>

<p align="center">
  <a href="images/51.png"><img src="images/51.png" alt="Рис. 51. Успешная регистрация" width="720"></a><br>
  <em>Рис. 51. Успешная регистрация</em>
</p>

После этого сервер был остановлен, и был сделан восьмой `feat` коммит (рис. 52).

<p align="center">
  <a href="images/52.png"><img src="images/52.png" alt="Рис. 52. Восьмой коммит" width="720"></a><br>
  <em>Рис. 52. Восьмой коммит</em>
</p>

---

## Задание 6.4. Напишите тесты для проверки обработки ошибок

В проект через `uv` были установлены пакеты `pytest` и `httpx`. В файле `test/test_error_handling.py` с использованием `TestClient` был реализован набор из шести тестов: проверки обработки `CustomExceptionA`, `CustomExceptionB`, `RequestValidationError`, `HTTPException`, неожиданного исключения `RuntimeError`, а также тест записи структурированных логов во временный файл и маскирования пароля с ожиданием сброса очереди через `logger.complete()`.

Запуск тестов командой `uv run python -m pytest -v` подтвердил успешное прохождение всех шести проверок (рис. 53).

<p align="center">
  <a href="images/53.png"><img src="images/53.png" alt="Рис. 53. Результаты выполнения тестов в pytest" width="720"></a><br>
  <em>Рис. 53. Результаты выполнения тестов в pytest</em>
</p>

После этого был сделан девятый `test` коммит (рис. 54).

<p align="center">
  <a href="images/54.png"><img src="images/54.png" alt="Рис. 54. Девятый коммит" width="720"></a><br>
  <em>Рис. 54. Девятый коммит</em>
</p>

---

## Задание 6.5. Добавьте ротацию логов по размеру файла

В файле `app/logging_config.py` была реализована функция `should_rotate`, объединяющая два условия ротации: достижение файлом `app.log` размера `MAX_LOG_SIZE_BYTES` и смену календарного дня (рис. 55). В конфигурации `logger.add` в функции `setup_logging` параметр `rotation` был заменён на `should_rotate` с сохранением хранения архивов за 7 дней и сжатия `gz` (рис. 56).

<p align="center">
  <img src="images/55.png" alt="Рис. 55. Функция ротации логов" width="641"><br>
  <em>Рис. 55. Функция ротации логов</em>
</p>

<p align="center">
  <img src="images/56.png" alt="Рис. 56. Подключение ротации в setup_logging" width="453"><br>
  <em>Рис. 56. Подключение ротации в setup_logging</em>
</p>

Проверка подтвердила корректное срабатывание механизма ротации и сжатия с образованием архива `.log.gz` и созданием нового файла `app.log` (рис. 57). Повторный запуск тестов `pytest` показал успешное прохождение всех шести проверок (рис. 58).

<p align="center">
  <img src="images/57.png" alt="Рис. 57. Архив ротированного лог-файла" width="536"><br>
  <em>Рис. 57. Архив ротированного лог-файла</em>
</p>

<p align="center">
  <a href="images/58.png"><img src="images/58.png" alt="Рис. 58. Повторный запуск тестов" width="720"></a><br>
  <em>Рис. 58. Повторный запуск тестов</em>
</p>

После этого был сделан десятый `feat` коммит (рис. 59).

<p align="center">
  <a href="images/59.png"><img src="images/59.png" alt="Рис. 59. Десятый коммит" width="720"></a><br>
  <em>Рис. 59. Десятый коммит</em>
</p>
