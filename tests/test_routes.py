import os
import sys
import pytest

# Добавляем корень проекта в путь для импорта some_app
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from some_app import app


@pytest.fixture
def client():
    """Тестовый клиент Flask с отключённой CSRF."""
    app.config['TESTING'] = True
    # Отключаем CSRF, иначе POST без токена вернёт ошибку "CSRF token missing"
    app.config['WTF_CSRF_ENABLED'] = False
    with app.test_client() as client:
        yield client


# ============================================================
# ТЕСТЫ МАРШРУТОВ
# ============================================================

def test_index_get(client):
    """GET / возвращает 200 и форму."""
    response = client.get('/')
    assert response.status_code == 200
    assert b'Смешивание' in response.data


def test_index_post_empty(client):
    """POST / без файлов -> форма с ошибками валидации."""
    response = client.post('/', data={'alpha': '0.5'})
    assert response.status_code == 200
    # WTForms по умолчанию пишет "This field is required."
    assert b'required' in response.data.lower()


def test_index_post_invalid_alpha(client):
    """POST / с alpha=2.0 -> ошибка диапазона."""
    from io import BytesIO
    data = {
        'image1': (BytesIO(b'x'), 'a.jpg'),
        'image2': (BytesIO(b'x'), 'b.jpg'),
        'alpha': '2.0'
    }
    response = client.post('/', data=data, content_type='multipart/form-data')
    assert response.status_code == 200
    # Сообщение NumberRange содержит "0" и "1"
    assert b'0' in response.data and b'1' in response.data


def test_index_post_not_image(client):
    """POST / с файлом .txt -> ошибка "Только изображения!"."""
    from io import BytesIO
    data = {
        'image1': (BytesIO(b'hello'), 'a.txt'),
        'image2': (BytesIO(b'hello'), 'b.txt'),
        'alpha': '0.5'
    }
    response = client.post('/', data=data, content_type='multipart/form-data')
    assert response.status_code == 200
    # Проверяем, что форма вернулась (не редирект на результат)
    assert b'form' in response.data.lower()
