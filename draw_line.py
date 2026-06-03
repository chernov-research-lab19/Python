import tkinter as tk
from tkinter import filedialog, messagebox
import pickle
import random

# ----------------------------
# Глобальные массивы
# ----------------------------

A = []
B = []
C = []

# ----------------------------
# Создание массивов
# ----------------------------

def create_arrays():

    global A, B, C

    k1 = random.uniform(0.5, 3.0)
    b1 = random.uniform(-5, 5)

    k2 = random.uniform(0.5, 3.0)
    b2 = random.uniform(-5, 5)

    k3 = random.uniform(-3.0, -0.5)
    b3 = random.uniform(0, 10)

    A = [[x, round(k1*x + b1, 2)] for x in range(8)]
    B = [[x, round(k2*x + b2, 2)] for x in range(8)]
    C = [[x, round(k3*x + b3, 2)] for x in range(8)]

    show_arrays()

# ----------------------------
# Отображение массивов
# ----------------------------

def show_arrays():

    text.delete("1.0", tk.END)

    text.insert(tk.END, "Линия A\n")
    for x, y in A:
        text.insert(tk.END, f"{x}\t{y}\n")

    text.insert(tk.END, "\nЛиния B\n")
    for x, y in B:
        text.insert(tk.END, f"{x}\t{y}\n")

    text.insert(tk.END, "\nЛиния C\n")
    for x, y in C:
        text.insert(tk.END, f"{x}\t{y}\n")

# ----------------------------
# Сохранение
# ----------------------------

def save_arrays():

    filename = filedialog.asksaveasfilename(
        defaultextension=".mac",
        filetypes=[("MAC files", "*.mac")]
    )

    if not filename:
        return

    with open(filename, "wb") as f:
        pickle.dump(
            {"A": A, "B": B, "C": C},
            f
        )

    messagebox.showinfo(
        "Сохранение",
        "Файл сохранён"
    )

# ----------------------------
# Загрузка
# ----------------------------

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
        "Файл загружен"
    )

# ----------------------------
# Таблица координат
# ----------------------------

def show_table(title, data):

    win = tk.Toplevel(root)
    win.title(title)
    win.geometry("300x300")

    txt = tk.Text(win)
    txt.pack(fill="both", expand=True)

    txt.insert("end", "X\tY\n")

    for x, y in data:
        txt.insert("end", f"{x}\t{y}\n")

    def copy_data():

        win.clipboard_clear()

        win.clipboard_append(
            txt.get("1.0", "end-1c")
        )

        messagebox.showinfo(
            "Буфер обмена",
            "Скопировано"
        )

    tk.Button(
        win,
        text="Копировать в буфер",
        command=copy_data
    ).pack(fill="x")

# ----------------------------
# График на Canvas
# ----------------------------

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
        width=800,
        height=600,
        bg="white"
    )

    canvas.pack(fill="both", expand=True)

    # Оси

    canvas.create_line(
        50, 550,
        750, 550,
        width=2
    )

    canvas.create_line(
        50, 550,
        50, 50,
        width=2
    )

    canvas.create_text(760, 550, text="X")
    canvas.create_text(50, 40, text="Y")

    all_y = []

    for arr in [A, B, C]:
        for p in arr:
            all_y.append(p[1])

    ymin = min(all_y)
    ymax = max(all_y)

    if ymax == ymin:
        ymax += 1

    def convert(points):

        result = []

        for x, y in points:

            px = 50 + x * 90

            py = 550 - (
                (y - ymin)
                / (ymax - ymin)
            ) * 450

            result.extend([px, py])

        return result

    lineA = canvas.create_line(
        convert(A),
        fill="red",
        width=3
    )

    lineB = canvas.create_line(
        convert(B),
        fill="blue",
        width=3
    )

    lineC = canvas.create_line(
        convert(C),
        fill="green",
        width=3
    )

    canvas.tag_bind(
        lineA,
        "<Button-1>",
        lambda e:
        show_table("Линия A", A)
    )

    canvas.tag_bind(
        lineB,
        "<Button-1>",
        lambda e:
        show_table("Линия B", B)
    )

    canvas.tag_bind(
        lineC,
        "<Button-1>",
        lambda e:
        show_table("Линия C", C)
    )

# ----------------------------
# Главное окно
# ----------------------------

root = tk.Tk()

root.title(
    "Три массива координат"
)

root.geometry("700x600")

tk.Button(
    root,
    text="Создать массивы",
    command=create_arrays
).pack(fill="x")

tk.Button(
    root,
    text="Сохранить .mac",
    command=save_arrays
).pack(fill="x")

tk.Button(
    root,
    text="Загрузить .mac",
    command=load_arrays
).pack(fill="x")

tk.Button(
    root,
    text="Построить график",
    command=plot_graph
).pack(fill="x")

text = tk.Text(
    root,
    width=80,
    height=25
)

text.pack(
    fill="both",
    expand=True
)

root.mainloop()