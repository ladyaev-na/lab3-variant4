import requests
import sys

def test_app():
    try:
        # Запрашиваем главную страницу
        r = requests.get('http://127.0.0.1:5000/')
        print(f"Status code: {r.status_code}")
        
        # Проверяем, что сервер ответил 200 OK
        assert r.status_code == 200, f"Ожидался 200, получен {r.status_code}"
        
        # Проверяем, что в ответе есть наша форма (ключевое слово из шаблона)
        assert 'Смешивание' in r.text, "Страница не содержит заголовок 'Смешивание'"
        
        print("Тесты успешно пройдены!")
        return 0
    except Exception as e:
        print(f"Тест провален: {e}")
        return 1

if __name__ == '__main__':
    sys.exit(test_app())
