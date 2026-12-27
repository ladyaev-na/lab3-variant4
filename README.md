# Лабораторная работа №3 — Вариант 4

## Описание
Веб-приложение для смешивания двух изображений по уровню α ∈ [0, 1] с визуализацией гистограмм распределения цветов по каналам R, G, B.

## Функциональность
- Загрузка двух изображений (JPG, PNG, GIF)
- Настройка уровня смешения от 0 до 1
- Отображение смешанного результата
- Гистограммы распределения цветов для исходных и результирующего изображений

## Технологии
- Python, Flask
- Pillow, Matplotlib, NumPy
- GitHub Actions (CI)
- Render (CD)

## Тесты
- Unit | tests/test_mixer.py | 4 теста | Математику смешения изображений и построение гистограмм
- Маршруты | tests/test_routes.py | 4 теста | HTTP-обработку, валидацию форм, обработку ошибок
- Интеграция | client.py | 1 тест | Работу всей связки: gunicorn → Flask → шаблоны


## 🏗 Архитектура приложения

```mermaid
graph TD
    A[Браузер пользователя] -->|HTTP GET/POST| B[Render PaaS]
    B -->|Procfile| C[Gunicorn WSGI-сервер]
    C -->|WSGI| D[Flask some_app.py]
    D -->|render_template| E[templates/*.html]
    D -->|вызывает| F[mixer.py]
    F -->|Pillow + NumPy| G[Смешивание пикселей]
    F -->|Matplotlib| H[Гистограммы R/G/B]
    D -->|сохраняет| I[static/uploads/]
    E -->|url_for| I
    I -->|отдаёт| A

    J[git push] --> K[GitHub Actions CI]
    K --> L[st.sh]
    L --> M[client.py + pytest]
    M -->|код 0| N[Зелёная сборка]
    M -->|код 1| O[Красная сборка]
```
