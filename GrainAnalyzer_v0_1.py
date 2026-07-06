\
"""
GrainAnalyzer_v0_1.py
Version 0.1
Author: OpenAI + Igor

Первый модуль проекта.
Назначение:
    Анализ уже сегментированной (бинарной) микроструктуры.

Пока реализовано:
    * загрузка изображения;
    * ввод масштаба;
    * поиск зерен (8-связность);
    * удаление зерен на границе;
    * вычисление площади и эквивалентного диаметра;
    * вывод статистики.

Требуемые библиотеки:
    pip install opencv-python scikit-image numpy
"""

import cv2
import numpy as np
from skimage.measure import label, regionprops


def load_image(path):
    """Загрузка изображения в оттенках серого."""
    image = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
    if image is None:
        raise FileNotFoundError(f"Не удалось открыть: {path}")
    return image


def is_binary(image):
    """Проверка, что изображение содержит только 0 и 255."""
    values = np.unique(image)
    return np.all(np.isin(values, [0, 255]))


def remove_border_grains(labels):
    """Удаление зерен, касающихся границы изображения."""
    border = np.unique(np.concatenate((
        labels[0, :], labels[-1, :],
        labels[:, 0], labels[:, -1]
    )))
    for value in border:
        labels[labels == value] = 0
    return label(labels > 0, connectivity=2)


def measure_grains(labels, scale):
    """Измерение площади и эквивалентного диаметра."""
    grains = []
    for region in regionprops(labels):
        area_px = region.area
        area_um2 = area_px * scale * scale
        diameter_um = np.sqrt(4.0 * area_px / np.pi) * scale

        grains.append({
            "id": region.label,
            "area_px": area_px,
            "area_um2": area_um2,
            "diameter_um": diameter_um
        })
    return grains


def main():
    print("=" * 50)
    print(" GrainAnalyzer v0.1 ")
    print("=" * 50)

    path = input("Введите путь к бинарному изображению: ").strip()
    scale = float(input("Введите масштаб (мкм/пикс): "))

    image = load_image(path)

    print(f"\nРазмер изображения: {image.shape[1]} x {image.shape[0]} пикселей")

    if not is_binary(image):
        print("\nВНИМАНИЕ!")
        print("Изображение не является строго бинарным.")
        print("Продолжаем анализ...\n")

    labels = label(image > 0, connectivity=2)
    labels = remove_border_grains(labels)

    grains = measure_grains(labels, scale)

    if not grains:
        print("Зерна не обнаружены.")
        return

    diameters = [g["diameter_um"] for g in grains]

    print("\n========== РЕЗУЛЬТАТЫ ==========")
    print(f"Количество зерен : {len(grains)}")
    print(f"Средний размер   : {np.mean(diameters):.3f} мкм")
    print(f"Минимальный      : {np.min(diameters):.3f} мкм")
    print(f"Максимальный     : {np.max(diameters):.3f} мкм")
    print(f"Медиана          : {np.median(diameters):.3f} мкм")
    print("=" * 32)


if __name__ == "__main__":
    main()
