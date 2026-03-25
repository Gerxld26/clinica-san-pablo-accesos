import io
import json
import shutil
import subprocess
import sys
import threading
import webbrowser
from pathlib import Path

import customtkinter as ctk
import requests
from PIL import Image, ImageOps


def get_runtime_dir():
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


def get_bundle_dir():
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parent


RUNTIME_DIR = get_runtime_dir()
BUNDLE_DIR = get_bundle_dir()
CONFIG_PATH = RUNTIME_DIR / "config.json"
BUNDLED_CONFIG_PATH = BUNDLE_DIR / "config.json"


def ensure_config_file():
    if CONFIG_PATH.exists():
        return

    if BUNDLED_CONFIG_PATH.exists():
        shutil.copyfile(BUNDLED_CONFIG_PATH, CONFIG_PATH)
        return

    default_config = {
        "api_url": "http://127.0.0.1:8000/api/links/",
        "window_title": "Accesos Clínica",
        "window_width": 1180,
        "window_height": 760
    }

    with open(CONFIG_PATH, "w", encoding="utf-8") as file:
        json.dump(default_config, file, ensure_ascii=False, indent=2)


def load_config():
    ensure_config_file()
    with open(CONFIG_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


class AccesosApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.config_data = load_config()
        self.api_url = self.config_data["api_url"]
        self.title(self.config_data.get("window_title", "Accesos Clínica"))
        self.geometry(f'{self.config_data.get("window_width", 1180)}x{self.config_data.get("window_height", 760)}')
        self.minsize(980, 640)

        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")

        self.all_items = []
        self.card_images = []

        self.build_ui()
        self.load_links()

    def build_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self.topbar = ctk.CTkFrame(self, corner_radius=0, fg_color="#f8fafc", height=88)
        self.topbar.grid(row=0, column=0, sticky="ew")
        self.topbar.grid_columnconfigure(0, weight=1)

        self.title_block = ctk.CTkFrame(self.topbar, fg_color="transparent")
        self.title_block.grid(row=0, column=0, sticky="w", padx=24, pady=18)

        self.title_label = ctk.CTkLabel(
            self.title_block,
            text="Accesos de la clínica",
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color="#0f172a"
        )
        self.title_label.pack(anchor="w")

        self.subtitle_label = ctk.CTkLabel(
            self.title_block,
            text="Cliente de escritorio conectado al panel web",
            font=ctk.CTkFont(size=14),
            text_color="#64748b"
        )
        self.subtitle_label.pack(anchor="w", pady=(4, 0))

        self.actions_block = ctk.CTkFrame(self.topbar, fg_color="transparent")
        self.actions_block.grid(row=0, column=1, sticky="e", padx=24, pady=18)

        self.search_entry = ctk.CTkEntry(
            self.actions_block,
            width=280,
            height=42,
            placeholder_text="Buscar acceso"
        )
        self.search_entry.grid(row=0, column=0, padx=(0, 10))
        self.search_entry.bind("<KeyRelease>", self.on_search)

        self.refresh_button = ctk.CTkButton(
            self.actions_block,
            text="Actualizar",
            width=120,
            height=42,
            command=self.load_links
        )
        self.refresh_button.grid(row=0, column=1)

        self.body = ctk.CTkFrame(self, fg_color="#eef2f7", corner_radius=0)
        self.body.grid(row=1, column=0, sticky="nsew")
        self.body.grid_rowconfigure(1, weight=1)
        self.body.grid_columnconfigure(0, weight=1)

        self.info_row = ctk.CTkFrame(self.body, fg_color="transparent")
        self.info_row.grid(row=0, column=0, sticky="ew", padx=24, pady=(20, 8))
        self.info_row.grid_columnconfigure(0, weight=1)

        self.status_label = ctk.CTkLabel(
            self.info_row,
            text="Cargando accesos...",
            font=ctk.CTkFont(size=14),
            text_color="#475569"
        )
        self.status_label.grid(row=0, column=0, sticky="w")

        self.cards_area = ctk.CTkScrollableFrame(
            self.body,
            fg_color="transparent",
            corner_radius=0
        )
        self.cards_area.grid(row=1, column=0, sticky="nsew", padx=24, pady=(0, 24))
        self.cards_area.grid_columnconfigure((0, 1, 2), weight=1)

    def clear_cards(self):
        for widget in self.cards_area.winfo_children():
            widget.destroy()
        self.card_images = []

    def load_links(self):
        self.status_label.configure(text="Cargando accesos...")
        self.refresh_button.configure(state="disabled")
        threading.Thread(target=self.fetch_links, daemon=True).start()

    def fetch_links(self):
        try:
            response = requests.get(self.api_url, timeout=20)
            response.raise_for_status()
            payload = response.json()
            items = payload.get("items", [])
            items.sort(key=lambda item: (item.get("orden", 0), item.get("nombre", "").lower()))
            self.after(0, lambda: self.on_links_loaded(items))
        except Exception as error:
            self.after(0, lambda: self.on_links_error(str(error)))

    def on_links_loaded(self, items):
        self.all_items = items
        self.refresh_button.configure(state="normal")
        self.render_cards(items)
        self.update_status(items)

    def on_links_error(self, error):
        self.all_items = []
        self.refresh_button.configure(state="normal")
        self.clear_cards()
        self.status_label.configure(text=f"No se pudo cargar la API: {error}")

        empty_box = ctk.CTkFrame(self.cards_area, corner_radius=18, fg_color="#ffffff")
        empty_box.grid(row=0, column=0, padx=6, pady=6, sticky="ew")
        empty_box.grid_columnconfigure(0, weight=1)

        empty_title = ctk.CTkLabel(
            empty_box,
            text="Sin conexión",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color="#0f172a"
        )
        empty_title.grid(row=0, column=0, padx=22, pady=(20, 6), sticky="w")

        empty_text = ctk.CTkLabel(
            empty_box,
            text="Verifica que Django esté ejecutándose y que la URL de la API sea correcta.",
            font=ctk.CTkFont(size=14),
            text_color="#64748b",
            wraplength=700,
            justify="left"
        )
        empty_text.grid(row=1, column=0, padx=22, pady=(0, 20), sticky="w")

    def update_status(self, items):
        total = len(items)
        if total == 1:
            text = "1 acceso disponible"
        else:
            text = f"{total} accesos disponibles"
        self.status_label.configure(text=text)

    def on_search(self, event=None):
        query = self.search_entry.get().strip().lower()

        if not query:
            filtered = self.all_items
        else:
            filtered = []
            for item in self.all_items:
                nombre = item.get("nombre", "").lower()
                categoria = item.get("categoria", "").lower()
                descripcion = item.get("descripcion", "").lower()
                navegador = item.get("navegador_label", "").lower()
                if query in nombre or query in categoria or query in descripcion or query in navegador:
                    filtered.append(item)

        self.render_cards(filtered)
        self.update_status(filtered)

    def render_cards(self, items):
        self.clear_cards()

        if not items:
            empty_box = ctk.CTkFrame(self.cards_area, corner_radius=18, fg_color="#ffffff")
            empty_box.grid(row=0, column=0, padx=6, pady=6, sticky="ew")
            empty_box.grid_columnconfigure(0, weight=1)

            empty_title = ctk.CTkLabel(
                empty_box,
                text="No hay resultados",
                font=ctk.CTkFont(size=22, weight="bold"),
                text_color="#0f172a"
            )
            empty_title.grid(row=0, column=0, padx=22, pady=(20, 6), sticky="w")

            empty_text = ctk.CTkLabel(
                empty_box,
                text="Prueba otra búsqueda o actualiza la lista.",
                font=ctk.CTkFont(size=14),
                text_color="#64748b"
            )
            empty_text.grid(row=1, column=0, padx=22, pady=(0, 20), sticky="w")
            return

        for index, item in enumerate(items):
            row = index // 3
            col = index % 3
            card = self.build_card(self.cards_area, item)
            card.grid(row=row, column=col, padx=8, pady=8, sticky="nsew")

    def build_card(self, parent, item):
        card = ctk.CTkFrame(parent, corner_radius=20, fg_color="#ffffff", border_width=1, border_color="#e2e8f0")
        card.grid_columnconfigure(0, weight=1)

        logo_image = self.get_logo_image(item.get("logo_url", ""))
        self.card_images.append(logo_image)

        logo_label = ctk.CTkLabel(card, text="", image=logo_image, width=88, height=88)
        logo_label.grid(row=0, column=0, padx=18, pady=(18, 10), sticky="w")

        name_label = ctk.CTkLabel(
            card,
            text=item.get("nombre", ""),
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color="#0f172a",
            anchor="w",
            justify="left",
            wraplength=280
        )
        name_label.grid(row=1, column=0, padx=18, sticky="ew")

        category_value = item.get("categoria", "").strip() or "Sin categoría"
        category_label = ctk.CTkLabel(
            card,
            text=category_value,
            font=ctk.CTkFont(size=14),
            text_color="#64748b",
            anchor="w"
        )
        category_label.grid(row=2, column=0, padx=18, pady=(4, 0), sticky="ew")

        browser_label = ctk.CTkLabel(
            card,
            text=item.get("navegador_label", "Predeterminado"),
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color="#334155",
            fg_color="#e2e8f0",
            corner_radius=999,
            height=30,
            padx=12
        )
        browser_label.grid(row=3, column=0, padx=18, pady=(14, 0), sticky="w")

        description_value = item.get("descripcion", "").strip() or "Acceso listo para apertura directa."
        description_label = ctk.CTkLabel(
            card,
            text=description_value,
            font=ctk.CTkFont(size=13),
            text_color="#475569",
            anchor="w",
            justify="left",
            wraplength=280
        )
        description_label.grid(row=4, column=0, padx=18, pady=(14, 0), sticky="ew")

        open_button = ctk.CTkButton(
            card,
            text="Abrir acceso",
            height=42,
            corner_radius=12,
            command=lambda data=item: self.open_link(data)
        )
        open_button.grid(row=5, column=0, padx=18, pady=(18, 18), sticky="ew")

        return card

    def get_logo_image(self, logo_url):
        try:
            if logo_url:
                response = requests.get(logo_url, timeout=15)
                response.raise_for_status()
                image = Image.open(io.BytesIO(response.content)).convert("RGBA")
            else:
                image = self.generate_placeholder()
        except Exception:
            image = self.generate_placeholder()

        image = ImageOps.contain(image, (72, 72))
        return ctk.CTkImage(light_image=image, dark_image=image, size=image.size)

    def generate_placeholder(self):
        return Image.new("RGBA", (72, 72), "#f8fafc")

    def open_link(self, item):
        url = item.get("url", "").strip()
        navegador = item.get("navegador_requerido", "default").strip().lower()

        try:
            if navegador == "edge":
                self.open_in_edge(url)
            elif navegador == "chrome":
                self.open_in_chrome(url)
            else:
                webbrowser.open(url)
            self.status_label.configure(text=f'Abierto: {item.get("nombre", "")}')
        except Exception as error:
            self.status_label.configure(text=f'No se pudo abrir {item.get("nombre", "")}: {error}')

    def open_in_edge(self, url):
        candidates = [
            r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        ]

        for path in candidates:
            if Path(path).exists():
                subprocess.Popen([path, url])
                return

        webbrowser.open(url)

    def open_in_chrome(self, url):
        candidates = [
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        ]

        for path in candidates:
            if Path(path).exists():
                subprocess.Popen([path, url])
                return

        webbrowser.open(url)


if __name__ == "__main__":
    app = AccesosApp()
    app.mainloop()