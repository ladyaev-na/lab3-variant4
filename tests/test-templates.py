import os
import sys
import pytest

# Добавляем корень проекта в путь
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from some_app import app


@pytest.fixture
def client():
    """Тестовый клиент Flask."""
    app.config['TESTING'] = True
    app.config['WTF_CSRF_ENABLED'] = False
    with app.test_client() as client:
        yield client


# ============================================================
# ТЕСТЫ РЕНДЕРИНГА ШАБЛОНОВ JINJA2
# ============================================================

def test_index_template_renders_form():
    """
    Проверяет, что шаблон index.html рендерит форму.
    Jinja2: {{ form.image1 }} должен сгенерировать <input type="file">
    """
    response = client.get('/')
    html = response.get_data(as_text=True)
    
    # Проверяем, что форма отрендерилась
    assert '<form' in html, "Тег <form> не найден"
    assert 'method="POST"' in html, "Атрибут method не найден"
    assert 'enctype="multipart/form-data"' in html, "enctype не найден"


def test_index_template_renders_fields():
    """
    Проверяет, что поля формы отрендерились через {{ form.field }}.
    WTForms генерирует HTML для каждого поля.
    """
    response = client.get('/')
    html = response.get_data(as_text=True)
    
    # WTForms генерирует input type="file" для FileField
    assert 'type="file"' in html, "Поле загрузки файла не отрендерилось"
    
    # WTForms генерирует input type="number" или text для FloatField
    assert 'type="number"' in html or 'type="text"' in html, "Поле alpha не отрендерилось"
    
    # Кнопка submit
    assert 'type="submit"' in html, "Кнопка отправки не отрендерилась"


def test_result_template_renders_alpha():
    """
    Проверяет, что шаблон result.html подставляет значение alpha через {{ alpha }}.
    """
    with app.app_context():
        from flask import render_template
        html = render_template('result.html', 
                               alpha=0.7,
                               mixed_image='test.png',
                               hist1='h1.png', 
                               hist2='h2.png', 
                               hist_mixed='hm.png')
        
        # {{ alpha }} должно замениться на 0.7
        assert '0.7' in html, "Значение alpha не подставилось в шаблон"


def test_result_template_renders_images():
    """
    Проверяет, что ссылки на изображения подставились через {{ url_for() }}.
    """
    with app.app_context():
        from flask import render_template
        html = render_template('result.html',
                               alpha=0.5,
                               mixed_image='/static/uploads/mixed.png',
                               hist1='/static/uploads/h1.png',
                               hist2='/static/uploads/h2.png',
                               hist_mixed='/static/uploads/hm.png')
        
        # Проверяем, что ссылки на картинки есть в HTML
        assert '/static/uploads/mixed.png' in html, "Ссылка на смешанное изображение не подставилась"
        assert '/static/uploads/h1.png' in html, "Ссылка на гистограмму 1 не подставилась"
        assert '/static/uploads/h2.png' in html, "Ссылка на гистограмму 2 не подставилась"
        assert '/static/uploads/hm.png' in html, "Ссылка на гистограмму смешанного не подставилась"


def test_result_template_renders_fieldset():
    """
    Проверяет, что шаблон использует <fieldset> и <legend> (требование методички).
    Jinja2: {% block content %} должен содержать эти теги.
    """
    with app.app_context():
        from flask import render_template
        html = render_template('result.html',
                               alpha=0.5,
                               mixed_image='test.png',
                               hist1='h1.png',
                               hist2='h2.png',
                               hist_mixed='hm.png')
        
        # Проверяем наличие fieldset и legend
        assert '<fieldset' in html, "Тег <fieldset> не найден в result.html"
        assert '<legend>' in html, "Тег <legend> не найден в result.html"


def test_base_template_inheritance():
    """
    Проверяет, что дочерние шаблоны наследуют base.html через {% extends %}.
    Блок {% block title %} должен подставиться.
    """
    with app.app_context():
        from flask import render_template
        html = render_template('index.html', form=None)
        
        # Проверяем, что title из index.html подставился в base.html
        assert '<title>Смешивание изображений</title>' in html, "Наследование шаблона не работает"
        
        # Проверяем, что content из index.html вставился в base.html
        assert '<form' in html, "Блок content не отрендерился"


def test_template_renders_errors():
    """
    Проверяет, что блок {% if form.field.errors %} работает.
    Если есть ошибки валидации, они должны отобразиться.
    """
    # Отправляем пустую форму — должны появиться ошибки
    response = client.post('/', data={})
    html = response.get_data(as_text=True)
    
    # WTForms добавляет класс error или текст ошибки
    assert 'required' in html.lower() or 'error' in html.lower(), "Ошибки валидации не отрендерились"
