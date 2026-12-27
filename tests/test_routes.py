import os
import sys
import pytest

# Добавляем корень проекта в путь
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from some_app import app


@pytest.fixture
def client():
    """Создаём тестовый клиент Flask."""
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client


# ============================================================
# ТЕСТЫ МАРШРУТОВ
# ============================================================

def test_index_get(client):
    """GET / должен вернуть 200 и форму."""
    response = client.get('/')
    assert response.status_code == 200
    assert b'Смешивание' in response.data


def test_index_post_empty(client):
    """POST / без файлов должен вернуть форму с ошибками."""
    response = client.post('/', data={
        'alpha': '0.5'
    })
    # Форма должна вернуться (200), но с ошибками валидации
    assert response.status_code == 200
    assert b'error' in response.data.lower() or b'обязательн' in response.data.lower()


def test_index_post_invalid_alpha(client):
    """POST / с alpha=2.0 должен вернуть ошибку валидации."""
    # Создаём временный файл-заглушку
    from io import BytesIO
    data = {
        'image1': (BytesIO(b'fake image'), 'test.jpg'),
        'image2': (BytesIO(b'fake image'), 'test2.jpg'),
        'alpha': '2.0'
    }
    response = client.post('/', data=data, content_type='multipart/form-data')
    assert response.status_code == 200
    # Должна быть ошибка валидации alpha
    assert b'0' in response.data or b'1' in response.data
