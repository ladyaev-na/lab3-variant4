#!/bin/bash
# Запускаем сервер в фоновом режиме
gunicorn --bind 127.0.0.1:5000 some_app:app &
APP_PID=$!

sleep 5

echo "=== Запуск интеграционного теста ==="
python3 client.py
TEST_RESULT=$?

echo "=== Запуск pytest ==="
python3 -m pytest tests/ -v
PYTEST_RESULT=$?

# Останавливаем сервер
kill -TERM $APP_PID
echo "Сервер остановлен."

# Если хоть один тест упал — возвращаем ошибку
if [ $TEST_RESULT -ne 0 ] || [ $PYTEST_RESULT -ne 0 ]; then
    exit 1
fi
exit 0
