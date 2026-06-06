import tkinter as tk
from tkinter import filedialog, messagebox
import pickle
import random


# =====================================================
# ГЛОБАЛЬНЫЕ МАССИВЫ
# Каждый элемент массива имеет вид:
# [X, Y]
# =====================================================

A = []
B = []
C = []
D = []
E = []
# =====================================================
# СОЗДАНИЕ МАССИВОВ
# =====================================================

def create_arrays():

    global A, B, C, D, E

    # случайные коэффициенты прямых
    k1 = random.uniform(0.5, 3.0)
    b1 = random.uniform(-5, 5)

    k2 = random.uniform(0.5, 3.0)
    b2 = random.uniform(-5, 5)

    k3 = random.uniform(-3.0, -0.5)
    b3 = random.uniform(0, 10)

    # формирование  8 точек для каждой прямой...

    A = []
    B = []
    C = []

    for x in range(8):
        y = round(k1 * x + b1, 2)
        A.append([x, y])

    for x in range(8):
        y = round(k2 * x + b2, 2)
        B.append([x, y])

    for x in range(8):
        y = round(k3 * x + b3, 2)
        C.append([x, y])

    show_arrays()

# =====================================================
# ВЫВОД МАССИВОВ В ТЕКСТОВОЕ ОКНО
# =====================================================

def show_arrays():

    text.delete("1.0", tk.END)

    text.insert(tk.END, "Линия A\n")

    for x, y in A:
        text.insert(
            tk.END,
            f"{x}\t{str(y).replace('.', ',')}\n"
        )

    text.insert(tk.END, "\nЛиния B\n")

    for x, y in B:
        text.insert(
            tk.END,
            f"{x}\t{str(y).replace('.', ',')}\n"
        )

    text.insert(tk.END, "\nЛиния C\n")

    for x, y in C:
        text.insert(
            tk.END,
            f"{x}\t{str(y).replace('.', ',')}\n"
        )

# =====================================================
# СОХРАНЕНИЕ В БИНАРНЫЙ ФАЙЛ .MAC
# =====================================================

def save_arrays():

    filename = filedialog.asksaveasfilename(
        defaultextension=".mac",
        filetypes=[("MAC files", "*.mac")]
    )

    if not filename:
        return

    data = {
        "A": A,
        "B": B,
        "C": C
    }

    with open(filename, "wb") as f:
        pickle.dump(data, f)

    messagebox.showinfo(
        "Сохранение",
        "Файл успешно сохранён"
    )

# =====================================================
# ЗАГРУЗКА ИЗ ФАЙЛА .MAC
# =====================================================

def load_arrays():

    global A, B, C

    filename = filedialog.askopenfilename(
        filetypes=[("MAC files", "*.mac")]
    )

    if not filename:
        return

    with open(filename, "rb") as f:
        data = pickle.load(f)

    A = data["A"]
    B = data["B"]
    C = data["C"]

    show_arrays()

    messagebox.showinfo(
        "Загрузка",
        "Файл успешно загружен"
    )

# =====================================================
# ОКНО С ТАБЛИЦЕЙ КООРДИНАТ
# =====================================================

def show_table(title, data):

    win = tk.Toplevel(root)

    win.title(title)
    win.geometry("400x300")

    txt = tk.Text(win)

    txt.pack(
        fill="both",
        expand=True
    )

    txt.insert("end", "X\tY\n")

    for x, y in data:

        y_text = str(y).replace(".", ",")

        txt.insert(
            "end",
            f"{x}\t{y_text}\n"
        )

    def copy_data():

        win.clipboard_clear()

        win.clipboard_append(
            txt.get("1.0", "end-1c")
        )

        messagebox.showinfo(
            "Буфер обмена",
            "Данные скопированы"
        )

    tk.Button(
        win,
        text="Копировать в буфер",
        command=copy_data
    ).pack(fill="x")

# =====================================================
# О ПРОГРАММЕ
# =====================================================

def show_about():

    messagebox.showinfo(
        "О программе",
        "Работа с массивами координат\n\n"
        "Версия 2.0\n"
        "Сохранение и чтение .MAC файлов\n"
        "Построение графиков на Canvas"
    )

# =====================================================
# ПОСТРОЕНИЕ ГРАФИКА
# =====================================================

def plot_graph():

    if len(A) == 0:

        messagebox.showwarning(
            "Внимание",
            "Создайте или загрузите массивы"
        )

        return

    win = tk.Toplevel(root)

    win.title("График")

    canvas = tk.Canvas(
        win,
        width=1000,
        height=700,
        bg="white"
    )

    canvas.pack(
        fill="both",
        expand=True
    )

    left = 80
    right = 900

    bottom = 620
    top = 80

    # ось X

    canvas.create_line(
        left,
        bottom,
        right,
        bottom,
        width=2
    )

    # ось Y

    canvas.create_line(
        left,
        bottom,
        left,
        top,
        width=2
    )

    canvas.create_text(
        right + 20,
        bottom,
        text="X"
    )

    canvas.create_text(
        left,
        top - 20,
        text="Y"
    )

    # определение диапазона Y

    all_y = []

    for arr in [A, B, C]:
        for x, y in arr:
            all_y.append(y)

    ymin = min(all_y)
    ymax = max(all_y)

    if ymin == ymax:
        ymax += 1

    # метки X

    for x in range(8):

        px = left + x * 100

        canvas.create_line(
            px,
            bottom - 5,
            px,
            bottom + 5
        )

        canvas.create_text(
            px,
            bottom + 20,
            text=str(x)
        )

    # метки Y

    for i in range(6):

        py = bottom - i * 100

        value = ymin + (ymax - ymin) * i / 5

        canvas.create_line(
            left - 5,
            py,
            left + 5,
            py
        )

        canvas.create_text(
            left - 35,
            py,
            text=f"{value:.1f}"
        )

    def draw_curve(data, color, title):

        points = []

        for x, y in data:

            px = left + x * 100

            py = bottom - (
                (y - ymin)
                /
                (ymax - ymin)
            ) * 500

            points.extend([px, py])

        line = canvas.create_line(
            points,
            fill=color,
            width=3
        )

        for x, y in data:

            px = left + x * 100

            py = bottom - (
                (y - ymin)
                /
                (ymax - ymin)
            ) * 500

            canvas.create_oval(
                px - 4,
                py - 4,
                px + 4,
                py + 4,
                fill=color
            )

            txt = (
                f"({x}; "
                f"{str(round(y,2)).replace('.', ',')})"
            )

            canvas.create_text(
                px + 30,
                py - 10,
                text=txt,
                font=("Arial", 8)
            )

        canvas.tag_bind(
            line,
            "<Button-1>",
            lambda e:
            show_table(title, data)
        )

    draw_curve(
        A,
        "red",
        "Линия A"
    )

    draw_curve(
        B,
        "blue",
        "Линия B"
    )

    draw_curve(
        C,
        "green",
        "Линия C"
    )

# =====================================================
# ГЛАВНОЕ ОКНО
# =====================================================

root = tk.Tk()

root.title(
    "Работа с массивами координат"
)

# полноэкранный режим Windows

root.state("zoomed")

# =====================================================
# МЕНЮ
# =====================================================

menubar = tk.Menu(root)

file_menu = tk.Menu(
    menubar,
    tearoff=0
)

file_menu.add_command(
    label="Создать массивы",
    command=create_arrays
)

file_menu.add_command(
    label="Сохранить",
    command=save_arrays
)

file_menu.add_command(
    label="Загрузить",
    command=load_arrays
)

file_menu.add_separator()

file_menu.add_command(
    label="Выход",
    command=root.quit
)

menubar.add_cascade(
    label="Файл",
    menu=file_menu
)

service_menu = tk.Menu(
    menubar,
    tearoff=0
)

service_menu.add_command(
    label="Построить график",
    command=plot_graph
)

menubar.add_cascade(
    label="Сервис",
    menu=service_menu
)

help_menu = tk.Menu(
    menubar,
    tearoff=0
)

help_menu.add_command(
    label="О программе",
    command=show_about
)

menubar.add_cascade(
    label="Справка",
    menu=help_menu
)

root.config(menu=menubar)

# =====================================================
# КНОПКИ
# =====================================================
tk.Button(
    root,
    text="Создать массивы",
    command=create_arrays
).pack(fill="x")

tk.Button(
    root,
    text="Сохранить .MAC",
    command=save_arrays
).pack(fill="x")

tk.Button(
    root,
    text="Загрузить .MAC",
    command=load_arrays
).pack(fill="x")

tk.Button(
    root,
    text="Построить график",
    command=plot_graph
).pack(fill="x")

# =====================================================
# ТЕКСТОВОЕ ПОЛЕ
# =====================================================

text = tk.Text(
    root,
    font=("Consolas", 10)
)

text.pack(
    fill="both",
    expand=True
)

# =====================================================
# ЗАПУСК
# =====================================================

root.mainloop()