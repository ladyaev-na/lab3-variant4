import os
import numpy as np
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def mix_images(img1: Image.Image, img2: Image.Image, alpha: float) -> Image.Image:
    """
    Смешивает два изображения по уровню alpha.
    alpha = 0 -> только img1, alpha = 1 -> только img2.
    """
    arr1 = np.array(img1, dtype=np.float32)
    arr2 = np.array(img2, dtype=np.float32)
    mixed = (1 - alpha) * arr1 + alpha * arr2
    mixed = np.clip(mixed, 0, 255).astype(np.uint8)
    return Image.fromarray(mixed)


def plot_histograms(img: Image.Image, filename: str, upload_dir: str) -> str:
    """Строит гистограмму распределения по каналам R, G, B."""
    arr = np.array(img)

    fig, axes = plt.subplots(1, 3, figsize=(12, 4))
    colors = ['red', 'green', 'blue']
    channels = ['R', 'G', 'B']

    for i, (color, channel) in enumerate(zip(colors, channels)):
        axes[i].hist(arr[:, :, i].flatten(), bins=256, range=(0, 256),
                     color=color, alpha=0.7)
        axes[i].set_title(f'Канал {channel}')
        axes[i].set_xlabel('Значение пикселя')
        axes[i].set_ylabel('Количество')

    plt.tight_layout()

    os.makedirs(upload_dir, exist_ok=True)
    filepath = os.path.join(upload_dir, filename)
    fig.savefig(filepath)
    plt.close(fig)

    return filename
