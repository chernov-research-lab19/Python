# GrainAnalyzer.py
# Версия 1.0
# GUI-анализатор зеренной структуры
# Автор: ChatGPT
#
# Требуются:
# pip install opencv-python scikit-image numpy pandas matplotlib openpyxl pillow

import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog
import cv2
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from skimage.measure import label, regionprops
from openpyxl import Workbook


class GrainAnalyzer:

    def __init__(self):
        self.image = None
        self.path = None
        self.scale = 1.0  # um/pixel

        self.root = tk.Tk()
        self.root.title("Grain Analyzer")

        tk.Button(self.root, text="Загрузить изображение",
                  command=self.load_image).pack(fill="x")

        tk.Button(self.root, text="Задать масштаб",
                  command=self.set_scale).pack(fill="x")

        tk.Button(self.root, text="Выполнить анализ",
                  command=self.analyze).pack(fill="x")

        self.info = tk.Text(self.root, height=20)
        self.info.pack(fill="both", expand=True)

    def log(self, text):
        self.info.insert("end", text + "\n")
        self.info.see("end")

    def load_image(self):
        path = filedialog.askopenfilename(
            filetypes=[("Images", "*.png *.bmp *.jpg *.tif *.tiff")]
        )
        if not path:
            return

        self.path = path
        self.image = cv2.imread(path, 0)

        self.log(f"Загружено: {path}")
        self.log(f"Размер: {self.image.shape}")

    def set_scale(self):

        px = simpledialog.askfloat(
            "Масштаб",
            "Длина линейки в пикселях:"
        )

        um = simpledialog.askfloat(
            "Масштаб",
            "Реальная длина (мкм):"
        )

        if px and um:
            self.scale = um / px
            self.log(f"Масштаб = {self.scale:.6f} мкм/пикс")

    def analyze(self):

        if self.image is None:
            messagebox.showerror("Ошибка", "Сначала загрузите изображение")
            return

        img = self.image.copy()

        _, bw = cv2.threshold(
            img,
            0,
            255,
            cv2.THRESH_BINARY + cv2.THRESH_OTSU
        )

        labels = label(bw > 0)

        border = np.unique(
            np.concatenate([
                labels[0, :],
                labels[-1, :],
                labels[:, 0],
                labels[:, -1]
            ])
        )

        for b in border:
            labels[labels == b] = 0

        labels = label(labels > 0)

        props = regionprops(labels)

        areas = []
        diameters = []

        for p in props:

            area_px = p.area

            deq_px = np.sqrt(
                4.0 * area_px / np.pi
            )

            area_um = area_px * self.scale**2
            deq_um = deq_px * self.scale

            areas.append(area_um)
            diameters.append(deq_um)

        if len(diameters) == 0:
            messagebox.showwarning(
                "Предупреждение",
                "Зерна не обнаружены"
            )
            return

        mean_d = np.mean(diameters)

        # ASTM (упрощённо)
        img_area_um2 = (
            img.shape[0]
            * img.shape[1]
            * self.scale**2
        )

        NA = len(diameters) / img_area_um2

        if NA > 0:
            G = 1 + np.log2(NA * 1e6)
        else:
            G = 0

        self.log("")
        self.log("===== РЕЗУЛЬТАТЫ =====")
        self.log(f"Количество зерен: {len(diameters)}")
        self.log(f"Средний размер: {mean_d:.3f} мкм")
        self.log(f"ASTM G ~ {G:.2f}")
        self.log(f"3D размер ~ {1.22*mean_d:.3f} мкм")

        df = pd.DataFrame({
            "Area_um2": areas,
            "Deq_um": diameters
        })

        csv_name = self.path + "_grains.csv"
        df.to_csv(csv_name, index=False)

        wb = Workbook()
        ws = wb.active
        ws.title = "Results"

        ws.append(["Area_um2", "Deq_um"])

        for a, d in zip(areas, diameters):
            ws.append([a, d])

        excel_name = self.path + "_grains.xlsx"
        wb.save(excel_name)

        plt.figure(figsize=(8, 5))
        plt.hist(diameters, bins=10)
        plt.xlabel("Размер зерна, мкм")
        plt.ylabel("Количество")
        plt.title("Распределение размеров зерен")
        plt.tight_layout()

        hist_name = self.path + "_histogram.png"
        plt.savefig(hist_name, dpi=300)
        plt.close()

        bins = np.histogram_bin_edges(diameters, bins=6)

        rgb = np.zeros(
            (labels.shape[0], labels.shape[1], 3),
            dtype=np.uint8
        )

        cmap = plt.cm.jet

        for p in props:

            area_px = p.area

            d = np.sqrt(
                4 * area_px / np.pi
            ) * self.scale

            cls = np.digitize(d, bins) - 1

            color = (
                np.array(cmap(cls / max(1, len(bins)-1))[:3])
                * 255
            ).astype(np.uint8)

            rgb[labels == p.label] = color

        color_name = self.path + "_grainmap.png"

        cv2.imwrite(
            color_name,
            cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
        )

        self.log("")
        self.log("Сохранено:")
        self.log(csv_name)
        self.log(excel_name)
        self.log(hist_name)
        self.log(color_name)

        self.log("")
        self.log("Примечание:")
        self.log("Saltykov 3D и Watershed будут добавлены в версии 2.0")

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    GrainAnalyzer().run()
GrainAnalyzer.py
