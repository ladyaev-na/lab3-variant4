import os
from flask import Flask, render_template, url_for
from flask_wtf import FlaskForm
from wtforms import FloatField, SubmitField
from wtforms.validators import DataRequired, NumberRange
from flask_wtf.file import FileField, FileAllowed, FileRequired
from werkzeug.utils import secure_filename
from PIL import Image

from mixer import mix_images, plot_histograms

app = Flask(__name__)
# Секретный ключ нужен для работы CSRF-защиты форм
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key')

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, 'static', 'uploads')
app.config['UPLOAD_FOLDER'] = UPLOAD_DIR
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # Ограничение 16 МБ

# Создаем папку для загрузок, если её нет
os.makedirs(UPLOAD_DIR, exist_ok=True)


class MixForm(FlaskForm):
    image1 = FileField('Первое изображение', validators=[
        FileRequired(),
        FileAllowed(['jpg', 'jpeg', 'png', 'gif'], 'Только изображения!')
    ])
    image2 = FileField('Второе изображение', validators=[
        FileRequired(),
        FileAllowed(['jpg', 'jpeg', 'png', 'gif'], 'Только изображения!')
    ])
    alpha = FloatField('Уровень смешения (0–1)', validators=[
        DataRequired(),
        NumberRange(min=0, max=1, message='Значение должно быть от 0 до 1')
    ])
    submit = SubmitField('Смешать')


@app.route('/', methods=['GET', 'POST'])
def index():
    form = MixForm()
    
    # Если форма отправлена и данные валидны
    if form.validate_on_submit():
        file1 = form.image1.data
        file2 = form.image2.data
        alpha = form.alpha.data

        # Безопасные имена файлов
        filename1 = secure_filename(file1.filename)
        filename2 = secure_filename(file2.filename)

        path1 = os.path.join(UPLOAD_DIR, filename1)
        path2 = os.path.join(UPLOAD_DIR, filename2)
        file1.save(path1)
        file2.save(path2)

        # Открываем картинки и приводим к RGB
        img1 = Image.open(path1).convert('RGB')
        img2 = Image.open(path2).convert('RGB')

        # Приводим обе картинки к одинаковому размеру (по минимальным сторонам)
        size = (min(img1.width, img2.width), min(img1.height, img2.height))
        img1 = img1.resize(size)
        img2 = img2.resize(size)

        # Смешиваем
        mixed = mix_images(img1, img2, alpha)

        # Сохраняем результат
        mixed_filename = f'mixed_{filename1}'
        mixed_path = os.path.join(UPLOAD_DIR, mixed_filename)
        mixed.save(mixed_path)

        # Строим гистограммы
        hist1 = plot_histograms(img1, 'hist1.png', UPLOAD_DIR)
        hist2 = plot_histograms(img2, 'hist2.png', UPLOAD_DIR)
        hist_mixed = plot_histograms(mixed, 'hist_mixed.png', UPLOAD_DIR)

        # Отдаем шаблон с результатами
        return render_template(
            'result.html',
            mixed_image=url_for('static', filename=f'uploads/{mixed_filename}'),
            hist1=url_for('static', filename=f'uploads/{hist1}'),
            hist2=url_for('static', filename=f'uploads/{hist2}'),
            hist_mixed=url_for('static', filename=f'uploads/{hist_mixed}'),
            alpha=alpha
        )

    # Если GET-запрос или ошибки валидации, показываем форму
    return render_template('index.html', form=form)


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
