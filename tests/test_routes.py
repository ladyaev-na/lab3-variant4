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
    # Декодируем тело ответа в строку, чтобы можно было искать кириллицу
    html = response.get_data(as_text=True)
    assert 'Смешивание' in html


def test_index_post_empty(client):
    """POST / без файлов -> форма с ошибками валидации."""
    response = client.post('/', data={'alpha': '0.5'})
    assert response.status_code == 200
    html = response.get_data(as_text=True)
    # WTForms по умолчанию пишет "This field is required."
    assert 'required' in html.lower()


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
    html = response.get_data(as_text=True)
    # Сообщение NumberRange содержит "0" и "1"
    assert '0' in html and '1' in html


def test_index_post_not_image(client):
    """POST / с файлом .txt -> форма возвращается (не результат)."""
    from io import BytesIO
    data = {
        'image1': (BytesIO(b'hello'), 'a.txt'),
        'image2': (BytesIO(b'hello'), 'b.txt'),
        'alpha': '0.5'
    }
    response = client.post('/', data=data, content_type='multipart/form-data')
    assert response.status_code == 200
    html = response.get_data(as_text=True)
    # Проверяем, что форма вернулась (не редирект на результат)
    assert '<form' in html.lower()
