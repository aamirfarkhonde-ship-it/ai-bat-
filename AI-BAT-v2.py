
# -*- coding: utf-8 -*-
"""
AI-BAT v3.2 Ultimate
Windows 7 x64 - Python 3.6
"""

import os
import sys
import json
import time
import ssl
import sqlite3
import threading
import urllib.request
import urllib.parse
import urllib.error
import webbrowser
import shutil
import zipfile
import tkinter as tk

from tkinter import ttk, filedialog, messagebox

APP_NAME = "AI-BAT v3.2 Ultimate"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.join(BASE_DIR, "projects")
IMAGE_DIR = os.path.join(BASE_DIR, "images")
EXPORT_DIR = os.path.join(BASE_DIR, "exports")

for folder in (PROJECT_DIR, IMAGE_DIR, EXPORT_DIR):
    if not os.path.exists(folder):
        os.makedirs(folder)

API_URL = "https://api.apifreellmkey.com/v1/chat/completions"
MODEL = "free-ai"

PERSONAS = {
    "دستیار هوشمند": "تو یک دستیار مفید و دقیق هستی.",
    "آلبرت اینشتین": "مانند یک معلم فیزیک و دانشمند توضیح بده.",
    "نیکولا تسلا": "مانند یک مخترع و مهندس خلاق پاسخ بده.",
    "لئوناردو داوینچی": "با نگاه هنری و علمی پاسخ بده.",
    "ماری کوری": "مانند یک دانشمند پژوهشگر پاسخ بده.",
    "دکتر حسابی": "با زبان علمی و آموزشی پاسخ بده.",
    "افلاطون": "با رویکرد فلسفی و منطقی پاسخ بده.",
    "ایلان ماسک": "با نگاه مهندسی و فناوری پاسخ بده."
}

PERSONA_IMAGES = {
    "آلبرت اینشتین": "einstein.png",
    "نیکولا تسلا": "tesla.png",
    "لئوناردو داوینچی": "davinci.png",
    "ماری کوری": "curie.png",
    "دکتر حسابی": "hessabi.png",
    "افلاطون": "plato.png",
    "ایلان ماسک": "elon.png"
}


class AIChatApp:

    def __init__(self, root):
        self.root = root
        self.root.title(APP_NAME)
        self.root.geometry("1200x760")
        self.root.minsize(850, 550)
        self.root.configure(bg="#10131c")

        self.db_path = os.path.join(BASE_DIR, "ai_bat.db")
        self.init_database()

        self.current_project = "پروژه پیش فرض"
        self.current_persona = "دستیار هوشمند"

        # شروع خالی؛ تاریخچه قدیمی خودکار نمایش داده نمی‌شود.
        self.history = []

        self.busy = False
        self.response_mode = "عادی"

        self.setup_style()
        self.build_interface()
        self.load_project_list()
        self.show_welcome()

    # ---------------- DATABASE ----------------

    def init_database(self):
        connection = sqlite3.connect(self.db_path)
        cursor = connection.cursor()

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE,
            created TEXT
        )
        """)

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            created TEXT
        )
        """)

        connection.commit()
        connection.close()

    # ---------------- STYLE ----------------

    def setup_style(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Vertical.TScrollbar",
            background="#30384a",
            troughcolor="#151a25",
            bordercolor="#151a25",
            arrowcolor="#ffffff"
        )

    # ---------------- INTERFACE ----------------

    def build_interface(self):

        self.main = tk.Frame(
            self.root,
            bg="#10131c"
        )
        self.main.pack(fill="both", expand=True)

        self.sidebar = tk.Frame(
            self.main,
            bg="#171c29",
            width=270
        )
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        self.build_sidebar()

        self.content = tk.Frame(
            self.main,
            bg="#10131c"
        )
        self.content.pack(
            side="right",
            fill="both",
            expand=True
        )

        self.build_chat()

    # ---------------- SIDEBAR ----------------

    def build_sidebar(self):

        title = tk.Label(
            self.sidebar,
            text="AI-BAT",
            font=("Arial", 23, "bold"),
            fg="#9c8cff",
            bg="#171c29"
        )
        title.pack(pady=(20, 5))

        subtitle = tk.Label(
            self.sidebar,
            text="Ultimate AI Assistant",
            font=("Arial", 9),
            fg="#9299aa",
            bg="#171c29"
        )
        subtitle.pack(pady=(0, 15))

        self.new_chat_button = tk.Button(
            self.sidebar,
            text="+ گفت‌وگوی جدید",
            command=self.new_chat,
            bg="#6554d9",
            fg="white",
            relief="flat",
            font=("Arial", 11, "bold"),
            cursor="hand2"
        )
        self.new_chat_button.pack(
            fill="x",
            padx=14,
            pady=6,
            ipady=9
        )

        tk.Label(
            self.sidebar,
            text="شخصیت هوش مصنوعی",
            bg="#171c29",
            fg="#aab1c4",
            font=("Arial", 10, "bold"),
            anchor="e"
        ).pack(fill="x", padx=15, pady=(20, 5))

        # اسکرول مستقل منوی کناری
        self.sidebar_area = tk.Frame(
            self.sidebar,
            bg="#171c29"
        )
        self.sidebar_area.pack(
            fill="both",
            expand=True,
            padx=5
        )

        self.sidebar_canvas = tk.Canvas(
            self.sidebar_area,
            bg="#171c29",
            highlightthickness=0
        )

        self.sidebar_scrollbar = ttk.Scrollbar(
            self.sidebar_area,
            orient="vertical",
            command=self.sidebar_canvas.yview
        )

        self.sidebar_canvas.configure(
            yscrollcommand=self.sidebar_scrollbar.set
        )

        self.sidebar_scrollbar.pack(side="right", fill="y")
        self.sidebar_canvas.pack(side="left", fill="both", expand=True)

        self.persona_frame = tk.Frame(
            self.sidebar_canvas,
            bg="#171c29"
        )

        self.persona_window = self.sidebar_canvas.create_window(
            (0, 0),
            window=self.persona_frame,
            anchor="nw"
        )

        self.persona_frame.bind(
            "<Configure>",
            lambda e: self.sidebar_canvas.configure(
                scrollregion=self.sidebar_canvas.bbox("all")
            )
        )

        self.sidebar_canvas.bind(
            "<Configure>",
            lambda e: self.sidebar_canvas.itemconfigure(
                self.persona_window,
                width=e.width
            )
        )

        self.persona_photos = {}

        for persona in PERSONAS:
            self.add_persona_button(persona)

        tk.Label(
            self.sidebar,
            text="پروژه‌ها",
            bg="#171c29",
            fg="#aab1c4",
            font=("Arial", 10, "bold"),
            anchor="e"
        ).pack(fill="x", padx=15, pady=(12, 4))

        self.project_list = tk.Listbox(
            self.sidebar,
            bg="#202637",
            fg="white",
            selectbackground="#6554d9",
            relief="flat",
            height=5,
            font=("Arial", 10)
        )
        self.project_list.pack(
            fill="x",
            padx=12,
            pady=5
        )

        self.project_list.bind(
            "<<ListboxSelect>>",
            self.open_selected_project
        )

        tk.Button(
            self.sidebar,
            text="باز کردن پوشه پروژه‌ها",
            command=self.open_projects_folder,
            bg="#252c3e",
            fg="white",
            relief="flat"
        ).pack(fill="x", padx=12, pady=5)

    # ---------------- PERSONAS ----------------

    def add_persona_button(self, persona):

        row = tk.Frame(
            self.persona_frame,
            bg="#171c29"
        )
        row.pack(fill="x", padx=8, pady=3)

        image_name = PERSONA_IMAGES.get(persona)
        image_path = os.path.join(IMAGE_DIR, image_name) if image_name else None

        if image_path and os.path.exists(image_path):
            try:
                from PIL import Image, ImageTk

                image = Image.open(image_path)
                image = image.resize((36, 36))
                photo = ImageTk.PhotoImage(image)

                self.persona_photos[persona] = photo

                image_label = tk.Label(
                    row,
                    image=photo,
                    bg="#171c29"
                )
                image_label.pack(side="right", padx=5)

            except Exception:
                pass

        button = tk.Button(
            row,
            text=persona,
            command=lambda p=persona: self.select_persona(p),
            bg="#252c3e",
            fg="white",
            activebackground="#6554d9",
            activeforeground="white",
            relief="flat",
            anchor="e",
            font=("Arial", 10)
        )
        button.pack(fill="x", expand=True, ipady=7)

    def select_persona(self, persona):

        self.current_persona = persona

        self.add_message(
            "assistant",
            "شخصیت فعال تغییر کرد: " + persona
        )

    # ---------------- CHAT ----------------

    def build_chat(self):

        header = tk.Frame(
            self.content,
            bg="#171c29",
            height=65
        )
        header.pack(fill="x")
        header.pack_propagate(False)

        self.header_title = tk.Label(
            header,
            text="دستیار هوشمند AI-BAT",
            bg="#171c29",
            fg="white",
            font=("Arial", 14, "bold")
        )
        self.header_title.pack(side="right", padx=20)

        self.chat_container = tk.Frame(
            self.content,
            bg="#10131c"
        )
        self.chat_container.pack(
            fill="both",
            expand=True,
            padx=12,
            pady=10
        )

        self.chat_canvas = tk.Canvas(
            self.chat_container,
            bg="#10131c",
            highlightthickness=0
        )

        self.chat_scrollbar = ttk.Scrollbar(
            self.chat_container,
            orient="vertical",
            command=self.chat_canvas.yview
        )

        self.chat_canvas.configure(
            yscrollcommand=self.chat_scrollbar.set
        )

        self.chat_scrollbar.pack(side="right", fill="y")
        self.chat_canvas.pack(side="left", fill="both", expand=True)

        self.messages_frame = tk.Frame(
            self.chat_canvas,
            bg="#10131c"
        )

        self.messages_window = self.chat_canvas.create_window(
            (0, 0),
            window=self.messages_frame,
            anchor="nw"
        )

        self.messages_frame.bind(
            "<Configure>",
            self.update_chat_scroll
        )

        self.chat_canvas.bind(
            "<Configure>",
            lambda e: self.chat_canvas.itemconfigure(
                self.messages_window,
                width=e.width
            )
        )

        self.input_area = tk.Frame(
            self.content,
            bg="#171c29"
        )
        self.input_area.pack(fill="x", padx=12, pady=12)

        self.message_input = tk.Text(
            self.input_area,
            height=4,
            bg="#252c3e",
            fg="white",
            insertbackground="white",
            relief="flat",
            font=("Arial", 11),
            wrap="word"
        )
        self.message_input.pack(
            fill="x",
            padx=10,
            pady=10
        )

        controls = tk.Frame(
            self.input_area,
            bg="#171c29"
        )
        controls.pack(fill="x", padx=10, pady=(0, 10))

        tk.Button(
            controls,
            text="ارسال پیام",
            command=self.send_message,
            bg="#6554d9",
            fg="white",
            relief="flat",
            font=("Arial", 10, "bold")
        ).pack(side="right", padx=4, ipadx=12, ipady=7)

        tk.Button(
            controls,
            text="تولید تصویر",
            command=self.generate_image,
            bg="#273d57",
            fg="white",
            relief="flat"
        ).pack(side="right", padx=4, ipadx=10, ipady=7)

        tk.Button(
            controls,
            text="بارگذاری فایل",
            command=self.upload_file,
            bg="#273d57",
            fg="white",
            relief="flat"
        ).pack(side="right", padx=4, ipadx=10, ipady=7)

        tk.Button(
            controls,
            text="نشانک‌ها",
            command=self.show_bookmarks,
            bg="#273d57",
            fg="white",
            relief="flat"
        ).pack(side="left", padx=4, ipadx=10, ipady=7)

        tk.Button(
            controls,
            text="خروجی TXT",
            command=self.export_txt,
            bg="#273d57",
            fg="white",
            relief="flat"
        ).pack(side="left", padx=4, ipadx=10, ipady=7)

        self.message_input.bind(
            "<Control-Return>",
            lambda e: self.send_message()
        )

        self.root.bind_all(
            "<MouseWheel>",
            self.on_mousewheel
        )

        self.root.bind_all(
            "<Prior>",
            lambda e: self.chat_canvas.yview_scroll(-1, "pages")
        )

        self.root.bind_all(
            "<Next>",
            lambda e: self.chat_canvas.yview_scroll(1, "pages")
        )

    # ---------------- SCROLL ----------------

    def update_chat_scroll(self, event=None):

        self.chat_canvas.configure(
            scrollregion=self.chat_canvas.bbox("all")
        )

        self.chat_canvas.after(
            40,
            lambda: self.chat_canvas.yview_moveto(1.0)
        )

    def on_mousewheel(self, event):

        widget = self.root.winfo_containing(
            event.x_root,
            event.y_root
        )

        current = widget

        while current:
            if current == self.sidebar_canvas:
                self.sidebar_canvas.yview_scroll(
                    int(-event.delta / 120),
                    "units"
                )
                return

            if current == self.chat_canvas:
                self.chat_canvas.yview_scroll(
                    int(-event.delta / 120),
                    "units"
                )
                return

            try:
                current = current.master
            except Exception:
                break

    # ---------------- MESSAGES ----------------

    def show_welcome(self):

        self.add_message(
            "assistant",
            "سلام! به AI-BAT خوش آمدید.\n"
            "پیام خود را بنویسید تا گفتگو را آغاز کنیم."
        )

    def add_message(self, role, content, image_url=None):

        bubble = tk.Frame(
            self.messages_frame,
            bg="#252c3e" if role == "user" else "#191f2d",
            padx=15,
            pady=12
        )

        bubble.pack(
            fill="x",
            padx=30,
            pady=7,
            anchor="e" if role == "user" else "w"
        )

        label = "شما" if role == "user" else "AI-BAT"

        tk.Label(
            bubble,
            text=label,
            bg=bubble["bg"],
            fg="#a99aff",
            font=("Arial", 9, "bold"),
            anchor="e"
        ).pack(fill="x")

        tk.Label(
            bubble,
            text=content,
            bg=bubble["bg"],
            fg="white",
            font=("Arial", 11),
            justify="right",
            anchor="e",
            wraplength=700
        ).pack(fill="x", pady=5)

        if image_url:
            tk.Button(
                bubble,
                text="باز کردن تصویر",
                command=lambda u=image_url: webbrowser.open(u),
                bg="#6554d9",
                fg="white",
                relief="flat"
            ).pack(anchor="e", pady=5)

        self.history.append({
            "role": role,
            "content": content,
            "image_url": image_url
        })

        self.save_history()

        self.chat_canvas.after(
            50,
            lambda: self.chat_canvas.yview_moveto(1.0)
        )

    # ---------------- PROJECTS ----------------

    def project_path(self, name):

        safe_name = "".join(
            c for c in name
            if c.isalnum() or c in " _-"
        )

        return os.path.join(PROJECT_DIR, safe_name)

    def save_history(self):

        path = self.project_path(self.current_project)

        if not os.path.exists(path):
            os.makedirs(path)

        history_file = os.path.join(
            path,
            "history.json"
        )

        try:
            with open(history_file, "w", encoding="utf-8") as file:
                json.dump(
                    self.history,
                    file,
                    ensure_ascii=False,
                    indent=4
                )
        except Exception as error:
            print(error)

    def load_project_list(self):

        self.project_list.delete(0, tk.END)

        if not os.path.exists(PROJECT_DIR):
            return

        for name in os.listdir(PROJECT_DIR):
            folder = os.path.join(PROJECT_DIR, name)

            if os.path.isdir(folder):
                self.project_list.insert(tk.END, name)

    def new_chat(self):

        self.history = []

        for widget in self.messages_frame.winfo_children():
            widget.destroy()

        self.current_project = "پروژه جدید " + time.strftime("%Y%m%d_%H%M%S")

        self.current_persona = "دستیار هوشمند"

        self.add_message(
            "assistant",
            "گفت‌وگوی جدید آماده است."
        )

        self.load_project_list()

    def open_selected_project(self, event=None):

        selection = self.project_list.curselection()

        if not selection:
            return

        name = self.project_list.get(selection[0])
        path = os.path.join(
            self.project_path(name),
            "history.json"
        )

        if not os.path.isfile(path):
            return

        try:
            with open(path, "r", encoding="utf-8") as file:
                data = json.load(file)

            self.current_project = name
            self.history = []

            for widget in self.messages_frame.winfo_children():
                widget.destroy()

            for item in data:
                self.add_message(
                    item.get("role", "assistant"),
                    item.get("content", ""),
                    item.get("image_url")
                )

        except Exception as error:
            messagebox.showerror(
                "خطا",
                str(error)
            )

    def open_projects_folder(self):

        os.startfile(PROJECT_DIR)

    # ---------------- API ----------------

    def get_api_key(self):

        key_file = os.path.join(BASE_DIR, "api_key.txt")

        if os.path.exists(key_file):
            with open(key_file, "r", encoding="utf-8") as file:
                return file.read().strip()

        return ""

    def build_messages(self):

        messages = [{
            "role": "system",
            "content": PERSONAS.get(
                self.current_persona,
                PERSONAS["دستیار هوشمند"]
            )
        }]

        for item in self.history[-20:]:
            if item.get("role") in ("user", "assistant"):
                messages.append({
                    "role": item["role"],
                    "content": item["content"]
                })

        return messages

    def send_message(self):

        if self.busy:
            return

        prompt = self.message_input.get(
            "1.0",
            "end"
        ).strip()

        if not prompt:
            return

        self.message_input.delete(
            "1.0",
            "end"
        )

        self.add_message("user", prompt)

        self.busy = True

        self.add_message(
            "assistant",
            "در حال دریافت پاسخ..."
        )

        threading.Thread(
            target=self.api_worker,
            args=(prompt,),
            daemon=True
        ).start()

    def api_worker(self, prompt):

        try:
            api_key = self.get_api_key()

            if not api_key:
                raise Exception(
                    "فایل api_key.txt ساخته نشده یا کلید API در آن قرار ندارد."
                )

            data = {
                "model": MODEL,
                "messages": self.build_messages(),
                "temperature": 0.7
            }

            encoded = json.dumps(data).encode("utf-8")

            request = urllib.request.Request(
                API_URL,
                data=encoded,
                headers={
                    "Content-Type": "application/json",
                    "Authorization": "Bearer " + api_key
                }
            )

            context = ssl.create_default_context()

            try:
                response = urllib.request.urlopen(
                    request,
                    timeout=90,
                    context=context
                )
            except Exception:
                response = urllib.request.urlopen(
                    request,
                    timeout=90
                )

            result = json.loads(
                response.read().decode("utf-8")
            )

            answer = result["choices"][0]["message"]["content"]

            self.root.after(
                0,
                lambda: self.finish_answer(answer)
            )

        except Exception as error:

            self.root.after(
                0,
                lambda: self.finish_answer(
                    "خطا در ارتباط با سرویس:\n" + str(error)
                )
            )

    def finish_answer(self, answer):

        self.busy = False

        children = self.messages_frame.winfo_children()

        if children:
            children[-1].destroy()

        if self.history and self.history[-1].get("content") == "در حال دریافت پاسخ...":
            self.history.pop()

        self.add_message(
            "assistant",
            answer
        )

    # ---------------- IMAGE GENERATION ----------------

    def generate_image(self):

        if self.busy:
            return

        from tkinter import simpledialog

        prompt = simpledialog.askstring(
            "تولید تصویر",
            "توضیح تصویر مورد نظر را وارد کنید:"
        )

        if not prompt:
            return

        self.add_message(
            "user",
            "درخواست تولید تصویر: " + prompt
        )

        self.add_message(
            "assistant",
            "در حال آماده‌سازی تصویر..."
        )

        threading.Thread(
            target=self.image_worker,
            args=(prompt,),
            daemon=True
        ).start()

    def image_worker(self, prompt):

        try:
            translated = prompt

            # تلاش برای ترجمه درخواست به انگلیسی
            try:
                query = urllib.parse.urlencode({
                    "client": "gtx",
                    "sl": "auto",
                    "tl": "en",
                    "dt": "t",
                    "q": prompt
                })

                url = "https://translate.googleapis.com/translate_a/single?" + query

                request = urllib.request.Request(
                    url,
                    headers={"User-Agent": "Mozilla/5.0"}
                )

                response = urllib.request.urlopen(
                    request,
                    timeout=20
                )

                result = json.loads(
                    response.read().decode("utf-8")
                )

                translated = "".join(
                    part[0] for part in result[0] if part[0]
                )

            except Exception:
                pass

            image_url = (
                "https://image.pollinations.ai/prompt/"
                + urllib.parse.quote(translated)
            )

            self.root.after(
                0,
                lambda: self.finish_image(image_url)
            )

        except Exception as error:

            self.root.after(
                0,
                lambda: self.finish_image(
                    "خطا در تولید تصویر: " + str(error)
                )
            )

    def finish_image(self, image_url):

        children = self.messages_frame.winfo_children()

        if children:
            children[-1].destroy()

        if image_url.startswith("خطا"):
            self.add_message("assistant", image_url)
        else:
            self.add_message(
                "assistant",
                "تصویر آماده شد. برای مشاهده روی دکمه زیر بزنید.",
                image_url
            )

    # ---------------- FILE UPLOAD ----------------

    def upload_file(self):

        path = filedialog.askopenfilename(
            title="انتخاب فایل",
            filetypes=[
                ("All supported", "*.txt *.pdf *.docx *.xlsx *.pptx"),
                ("Text", "*.txt"),
                ("PDF", "*.pdf"),
                ("Word", "*.docx"),
                ("Excel", "*.xlsx"),
                ("PowerPoint", "*.pptx")
            ]
        )

        if not path:
            return

        extension = os.path.splitext(path)[1].lower()

        try:
            content = ""

            if extension == ".txt":
                with open(path, "r", encoding="utf-8") as file:
                    content = file.read()

            elif extension == ".pdf":
                try:
                    import PyPDF2

                    reader = PyPDF2.PdfReader(path)

                    for page in reader.pages:
                        content += page.extract_text() or ""

                except ImportError:
                    raise Exception(
                        "برای PDF باید PyPDF2 نصب باشد."
                    )

            elif extension == ".docx":
                try:
                    from docx import Document

                    document = Document(path)

                    content = "\n".join(
                        p.text for p in document.paragraphs
                    )

                except ImportError:
                    raise Exception(
                        "برای DOCX باید python-docx نصب باشد."
                    )

            elif extension == ".xlsx":
                try:
                    import openpyxl

                    workbook = openpyxl.load_workbook(
                        path,
                        data_only=True
                    )

                    for sheet in workbook.worksheets:
                        content += "\n" + sheet.title + "\n"

                        for row in sheet.iter_rows(values_only=True):
                            content += " | ".join(
                                str(value) if value is not None else ""
                                for value in row
                            ) + "\n"

                except ImportError:
                    raise Exception(
                        "برای XLSX باید openpyxl نصب باشد."
                    )

            elif extension == ".pptx":
                try:
                    from pptx import Presentation

                    presentation = Presentation(path)

                    for slide in presentation.slides:
                        for shape in slide.shapes:
                            if hasattr(shape, "text"):
                                content += shape.text + "\n"

                except ImportError:
                    raise Exception(
                        "برای PPTX باید python-pptx نصب باشد."
                    )

            if not content.strip():
                content = "متنی از این فایل استخراج نشد."

            self.add_message(
                "user",
                "فایل بارگذاری شد: " + os.path.basename(path)
            )

            self.message_input.insert(
                "1.0",
                "لطفاً محتوای فایل زیر را بررسی کن:\n\n" + content[:12000]
            )

        except Exception as error:

            messagebox.showerror(
                "خطای بارگذاری فایل",
                str(error)
            )

    # ---------------- BOOKMARKS ----------------

    def bookmark_path(self):

        path = self.project_path(self.current_project)

        if not os.path.exists(path):
            os.makedirs(path)

        return os.path.join(path, "bookmarks.json")

    def show_bookmarks(self):

        path = self.bookmark_path()

        bookmarks = []

        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as file:
                    bookmarks = json.load(file)
            except Exception:
                bookmarks = []

        if self.history:
            bookmarks.append(self.history[-1])

            with open(path, "w", encoding="utf-8") as file:
                json.dump(
                    bookmarks,
                    file,
                    ensure_ascii=False,
                    indent=4
                )

        window = tk.Toplevel(self.root)
        window.title("نشانک‌ها")
        window.geometry("600x400")
        window.configure(bg="#171c29")

        text = tk.Text(
            window,
            bg="#252c3e",
            fg="white",
            wrap="word",
            font=("Arial", 10)
        )
        text.pack(fill="both", expand=True, padx=10, pady=10)

        for item in bookmarks:
            text.insert(
                "end",
                item.get("role", "") + "\n"
                + item.get("content", "") + "\n\n"
            )

        text.configure(state="disabled")

    # ---------------- EXPORT ----------------

    def export_txt(self):

        path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text File", "*.txt")]
        )

        if not path:
            return

        with open(path, "w", encoding="utf-8") as file:

            for item in self.history:
                file.write(
                    item["role"] + ":\n"
                    + item["content"] + "\n\n"
                )

        messagebox.showinfo(
            "خروجی",
            "فایل ذخیره شد."
        )

    def export_project_zip(self):

        path = filedialog.asksaveasfilename(
            defaultextension=".zip",
            filetypes=[("ZIP", "*.zip")]
        )

        if not path:
            return

        folder = self.project_path(self.current_project)

        with zipfile.ZipFile(
            path,
            "w",
            zipfile.ZIP_DEFLATED
        ) as archive:

            if os.path.isdir(folder):
                for root, dirs, files in os.walk(folder):
                    for name in files:
                        full = os.path.join(root, name)

                        archive.write(
                            full,
                            os.path.relpath(full, folder)
                        )

        messagebox.showinfo(
            "ZIP",
            "پروژه بسته‌بندی شد."
        )


def main():

    root = tk.Tk()

    app = AIChatApp(root)

    root.mainloop()


if __name__ == "__main__":
    main()
