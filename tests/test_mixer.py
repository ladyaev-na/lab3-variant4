import os
import numpy as np
from PIL import Image
import sys

# Добавляем корень проекта в путь, чтобы импортировать mixer
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from mixer import mix_images, plot_histograms


# ============================================================
# UNIT-ТЕСТЫ ДЛЯ mix_images
# ============================================================

def test_mix_alpha_zero():
    """При alpha=0 должно вернуться первое изображение."""
    img1 = Image.new('RGB', (10, 10), color=(255, 0, 0))  # Красный
    img2 = Image.new('RGB', (10, 10), color=(0, 0, 255))  # Синий
    result = mix_images(img1, img2, 0.0)
    arr = np.array(result)
    # Все пиксели должны быть красными
    assert arr[0, 0, 0] == 255, "Канал R должен быть 255"
    assert arr[0, 0, 2] == 0, "Канал B должен быть 0"


def test_mix_alpha_one():
    """При alpha=1 должно вернуться второе изображение."""
    img1 = Image.new('RGB', (10, 10), color=(255, 0, 0))
    img2 = Image.new('RGB', (10, 10), color=(0, 0, 255))
    result = mix_images(img1, img2, 1.0)
    arr = np.array(result)
    # Все пиксели должны быть синими
    assert arr[0, 0, 0] == 0, "Канал R должен быть 0"
    assert arr[0, 0, 2] == 255, "Канал B должен быть 255"


def test_mix_alpha_half():
    """При alpha=0.5 должно быть среднее арифметическое."""
    img1 = Image.new('RGB', (10, 10), color=(200, 0, 0))
    img2 = Image.new('RGB', (10, 10), color=(0, 0, 200))
    result = mix_images(img1, img2, 0.5)
    arr = np.array(result)
    # Среднее между 200 и 0 = 100
    assert arr[0, 0, 0] == 100, f"Ожидалось 100, получено {arr[0, 0, 0]}"
    assert arr[0, 0, 2] == 100, f"Ожидалось 100, получено {arr[0, 0, 2]}"


# ============================================================
# UNIT-ТЕСТЫ ДЛЯ plot_histograms
# ============================================================

def test_plot_histograms_creates_file():
    """Функция должна создать файл гистограммы."""
    img = Image.new('RGB', (50, 50), color=(128, 64, 32))
    upload_dir = os.path.join(os.path.dirname(__file__), 'test_output')
    os.makedirs(upload_dir, exist_ok=True)
    
    filename = plot_histograms(img, 'test_hist.png', upload_dir)
    filepath = os.path.join(upload_dir, filename)
    
    assert os.path.exists(filepath), "Файл гистограммы не создан"
    assert os.path.getsize(filepath) > 0, "Файл гистограммы пустой"
    
    # Удаляем тестовый файл
    os.remove(filepath)
    os.rmdir(upload_dir)
