import tkinter as tk
from tkinter import ttk, messagebox
import json
import os

DATA_FILE = "movies.json"


class MovieLibrary:
    def __init__(self, root):
        self.root = root
        self.root.title("Movie Library (Библиотека фильмов)")
        self.root.geometry("800x600")

        self.movies = []  # список словарей с фильмами

        # --- Фрейм ввода ---
        input_frame = ttk.LabelFrame(root, text="Новый фильм", padding=10)
        input_frame.grid(row=0, column=0, padx=10, pady=10, sticky="ew")

        ttk.Label(input_frame, text="Название:").grid(row=0, column=0, sticky="w")
        self.title_entry = ttk.Entry(input_frame, width=30)
        self.title_entry.grid(row=0, column=1, padx=5, pady=2, sticky="w")

        ttk.Label(input_frame, text="Жанр:").grid(row=1, column=0, sticky="w")
        self.genre_entry = ttk.Entry(input_frame, width=30)
        self.genre_entry.grid(row=1, column=1, padx=5, pady=2, sticky="w")

        ttk.Label(input_frame, text="Год выпуска:").grid(row=2, column=0, sticky="w")
        self.year_entry = ttk.Entry(input_frame, width=10)
        self.year_entry.grid(row=2, column=1, padx=5, pady=2, sticky="w")

        ttk.Label(input_frame, text="Рейтинг (0–10):").grid(row=3, column=0, sticky="w")
        self.rating_entry = ttk.Entry(input_frame, width=10)
        self.rating_entry.grid(row=3, column=1, padx=5, pady=2, sticky="w")

        ttk.Button(input_frame, text="Добавить фильм", command=self.add_movie).grid(
            row=4, column=0, columnspan=2, pady=10
        )

        # --- Таблица ---
        table_frame = ttk.LabelFrame(root, text="Список фильмов", padding=10)
        table_frame.grid(row=1, column=0, padx=10, pady=10, sticky="nsew")

        columns = ("title", "genre", "year", "rating")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=12)
        self.tree.heading("title", text="Название")
        self.tree.heading("genre", text="Жанр")
        self.tree.heading("year", text="Год")
        self.tree.heading("rating", text="Рейтинг")
        self.tree.column("title", width=250)
        self.tree.column("genre", width=150)
        self.tree.column("year", width=80)
        self.tree.column("rating", width=80)
        self.tree.grid(row=0, column=0, sticky="nsew")

        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.tree.configure(yscrollcommand=scrollbar.set)

        # --- Фильтры ---
        filter_frame = ttk.LabelFrame(root, text="Фильтры", padding=10)
        filter_frame.grid(row=2, column=0, padx=10, pady=10, sticky="ew")

        ttk.Label(filter_frame, text="Жанр (содержит):").grid(row=0, column=0, sticky="w")
        self.filter_genre = ttk.Entry(filter_frame, width=15)
        self.filter_genre.grid(row=0, column=1, padx=5)

        ttk.Label(filter_frame, text="Год от:").grid(row=0, column=2, padx=(20, 5))
        self.filter_year_from = ttk.Entry(filter_frame, width=8)
        self.filter_year_from.grid(row=0, column=3)

        ttk.Label(filter_frame, text="до:").grid(row=0, column=4, padx=5)
        self.filter_year_to = ttk.Entry(filter_frame, width=8)
        self.filter_year_to.grid(row=0, column=5)

        ttk.Button(filter_frame, text="Применить фильтр", command=self.apply_filter).grid(
            row=0, column=6, padx=15
        )
        ttk.Button(filter_frame, text="Сбросить фильтр", command=self.load_movies_to_tree).grid(
            row=0, column=7, padx=5
        )

        # --- Кнопки управления ---
        ctrl_frame = ttk.Frame(root)
        ctrl_frame.grid(row=3, column=0, pady=10)

        ttk.Button(ctrl_frame, text="Сохранить в JSON", command=self.save_to_json).pack(
            side=tk.LEFT, padx=5
        )
        ttk.Button(ctrl_frame, text="Загрузить из JSON", command=self.load_from_json).pack(
            side=tk.LEFT, padx=5
        )

        # Растяжение
        root.columnconfigure(0, weight=1)
        root.rowconfigure(1, weight=1)
        table_frame.columnconfigure(0, weight=1)
        table_frame.rowconfigure(0, weight=1)

        self.load_from_json()

    def add_movie(self):
        title = self.title_entry.get().strip()
        genre = self.genre_entry.get().strip()
        year_str = self.year_entry.get().strip()
        rating_str = self.rating_entry.get().strip()

        # Проверка названия
        if not title:
            messagebox.showerror("Ошибка", "Название не может быть пустым")
            return

        # Проверка жанра
        if not genre:
            messagebox.showerror("Ошибка", "Жанр не может быть пустым")
            return

        # Проверка года
        if not year_str.isdigit():
            messagebox.showerror("Ошибка", "Год должен быть целым числом")
            return
        year = int(year_str)
        # разумный диапазон (необязательно, но можно)
        if year < 1888 or year > 2100:
            messagebox.showerror("Ошибка", "Год должен быть в пределах 1888–2100")
            return

        # Проверка рейтинга
        try:
            rating = float(rating_str)
            if rating < 0 or rating > 10:
                raise ValueError
        except ValueError:
            messagebox.showerror("Ошибка", "Рейтинг должен быть числом от 0 до 10")
            return

        movie = {
            "title": title,
            "genre": genre,
            "year": year,
            "rating": rating
        }

        self.movies.append(movie)
        self.tree.insert("", tk.END, values=(title, genre, year, rating))

        self.title_entry.delete(0, tk.END)
        self.genre_entry.delete(0, tk.END)
        self.year_entry.delete(0, tk.END)
        self.rating_entry.delete(0, tk.END)

        messagebox.showinfo("Успех", "Фильм добавлен")

    def save_to_json(self):
        try:
            with open(DATA_FILE, "w", encoding="utf-8") as f:
                json.dump(self.movies, f, ensure_ascii=False, indent=4)
            messagebox.showinfo("Сохранение", f"Данные сохранены в {DATA_FILE}")
        except Exception as e:
            messagebox.showerror("Ошибка сохранения", str(e))

    def load_from_json(self):
        if not os.path.exists(DATA_FILE):
            return
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                self.movies = json.load(f)
            self.load_movies_to_tree()
        except Exception as e:
            messagebox.showerror("Ошибка загрузки", str(e))

    def load_movies_to_tree(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for m in self.movies:
            self.tree.insert("", tk.END, values=(
                m["title"], m["genre"], m["year"], m["rating"]
            ))

    def apply_filter(self):
        genre_text = self.filter_genre.get().strip().lower()
        year_from_str = self.filter_year_from.get().strip()
        year_to_str = self.filter_year_to.get().strip()

        # Парсинг года от
        year_from = None
        if year_from_str:
            if not year_from_str.isdigit():
                messagebox.showerror("Ошибка", "Год 'от' должен быть целым числом")
                return
            year_from = int(year_from_str)

        # Парсинг года до
        year_to = None
        if year_to_str:
            if not year_to_str.isdigit():
                messagebox.showerror("Ошибка", "Год 'до' должен быть целым числом")
                return
            year_to = int(year_to_str)

        # Фильтрация
        filtered = []
        for m in self.movies:
            # Фильтр по жанру (подстрока без учёта регистра)
            if genre_text and genre_text not in m["genre"].lower():
                continue
            # Фильтр по году "от"
            if year_from is not None and m["year"] < year_from:
                continue
            # Фильтр по году "до"
            if year_to is not None and m["year"] > year_to:
                continue
            filtered.append(m)

        for row in self.tree.get_children():
            self.tree.delete(row)
        for m in filtered:
            self.tree.insert("", tk.END, values=(
                m["title"], m["genre"], m["year"], m["rating"]
            ))


if __name__ == "__main__":
    root = tk.Tk()
    app = MovieLibrary(root)
    root.mainloop()