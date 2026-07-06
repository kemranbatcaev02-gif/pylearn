"""Экран темы: Лекция -> Практика -> Тест (переключается сегмент-кнопкой)."""
import customtkinter as ctk

from app import config, db, runner, profile
from app.config import Colors, Fonts
from app.ui import widgets

sub = profile.substitute  # короткий алиас для подстановки данных пользователя


class TopicView(ctk.CTkFrame):
    def __init__(self, master, on_progress_change=None, **kwargs):
        super().__init__(master, fg_color=Colors.BG, corner_radius=0, **kwargs)
        self.topic = None
        self.on_progress_change = on_progress_change or (lambda: None)

        # Шапка
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=32, pady=(24, 4))
        self.title_lbl = ctk.CTkLabel(header, text="", font=Fonts.TITLE,
                                      text_color=Colors.TEXT, anchor="w", justify="left")
        self.title_lbl.pack(side="left")
        self.badge = widgets.StatusBadge(header, config.STATUS_NEW)
        self.badge.pack(side="right", pady=8)

        # Переключатель этапов
        self.segment = ctk.CTkSegmentedButton(
            self, values=["📖 Лекция", "⌨️ Практика", "🧠 Тест"],
            font=Fonts.BODY, command=self._on_segment,
            selected_color=Colors.ACCENT, selected_hover_color=Colors.ACCENT_HOV,
            unselected_color=Colors.SURFACE, unselected_hover_color=Colors.SURFACE_2,
            fg_color=Colors.SURFACE, height=38,
        )
        self.segment.pack(fill="x", padx=32, pady=(8, 12))

        # Контейнер под панели
        self.container = ctk.CTkFrame(self, fg_color="transparent")
        self.container.pack(fill="both", expand=True, padx=32, pady=(0, 24))

        self.lecture_panel = LecturePanel(self.container, self)
        self.practice_panel = PracticePanel(self.container, self)
        self.test_panel = TestPanel(self.container, self)
        self._panels = {
            "📖 Лекция": self.lecture_panel,
            "⌨️ Практика": self.practice_panel,
            "🧠 Тест": self.test_panel,
        }

    # --- API ---
    def load_topic(self, topic):
        self.topic = topic
        self.title_lbl.configure(text=topic.title)
        self._refresh_badge()
        self.lecture_panel.load(topic)
        self.practice_panel.load(topic)
        self.test_panel.load(topic)
        self.show_segment("📖 Лекция")

    def show_segment(self, name: str):
        self.segment.set(name)
        self._on_segment(name)

    def _on_segment(self, name: str):
        for panel in self._panels.values():
            panel.pack_forget()
        self._panels[name].pack(fill="both", expand=True)

    def _refresh_badge(self):
        prog = db.get_progress(self.topic.id)
        self.badge.destroy()
        self.badge = widgets.StatusBadge(self.title_lbl.master, prog["status"])
        self.badge.pack(side="right", pady=8)

    def notify_progress(self):
        self._refresh_badge()
        self.on_progress_change()


# ---------------------------------------------------------------- Лекция
class LecturePanel(ctk.CTkFrame):
    def __init__(self, master, parent_view):
        super().__init__(master, fg_color="transparent")
        self.parent_view = parent_view
        self.scroll = ctk.CTkScrollableFrame(self, fg_color=Colors.SURFACE, corner_radius=14)
        self.scroll.pack(fill="both", expand=True)
        self.footer = ctk.CTkFrame(self, fg_color="transparent")
        self.footer.pack(fill="x", pady=(12, 0))
        self.next_btn = ctk.CTkButton(
            self.footer, text="Прочитал(а) — к практике  →", height=40,
            font=Fonts.BODY, fg_color=Colors.ACCENT, hover_color=Colors.ACCENT_HOV,
            command=self._done,
        )
        self.next_btn.pack(side="right")

    def load(self, topic):
        widgets.render_lecture(self.scroll, sub(topic.lecture_md))

    def _done(self):
        db.mark_lecture_read(self.parent_view.topic.id)
        self.parent_view.notify_progress()
        self.parent_view.show_segment("⌨️ Практика")


# ---------------------------------------------------------------- Практика
class PracticePanel(ctk.CTkScrollableFrame):
    def __init__(self, master, parent_view):
        super().__init__(master, fg_color="transparent")
        self.parent_view = parent_view
        self.topic = None
        self.idx = 0

    def load(self, topic):
        self.topic = topic
        self.idx = 0
        self._render()

    def _render(self):
        for c in self.winfo_children():
            c.destroy()

        tasks = self.topic.practice
        if not tasks:
            ctk.CTkLabel(self, text="Для этой темы практики нет — переходи к тесту 🧠",
                         font=Fonts.BODY, text_color=Colors.TEXT_MUTED).pack(pady=40)
            return

        task = tasks[self.idx]

        # Навигация по задачам
        if len(tasks) > 1:
            nav = ctk.CTkFrame(self, fg_color="transparent")
            nav.pack(fill="x", pady=(0, 8))
            ctk.CTkLabel(nav, text=f"Задача {self.idx + 1} из {len(tasks)}",
                         font=Fonts.SMALL, text_color=Colors.TEXT_MUTED).pack(side="left")
            if self.idx > 0:
                ctk.CTkButton(nav, text="← пред.", width=80, font=Fonts.SMALL,
                              fg_color=Colors.SURFACE, hover_color=Colors.SURFACE_2,
                              command=self._prev).pack(side="right", padx=4)
            if self.idx < len(tasks) - 1:
                ctk.CTkButton(nav, text="след. →", width=80, font=Fonts.SMALL,
                              fg_color=Colors.SURFACE, hover_color=Colors.SURFACE_2,
                              command=self._next).pack(side="right", padx=4)

        # Условие
        card = ctk.CTkFrame(self, fg_color=Colors.SURFACE, corner_radius=14)
        card.pack(fill="x", pady=(0, 12))
        ctk.CTkLabel(card, text="Задание", font=Fonts.H2, text_color=Colors.ACCENT_2,
                     anchor="w").pack(fill="x", padx=16, pady=(12, 2))
        ctk.CTkLabel(card, text=sub(task.prompt), font=Fonts.BODY, text_color=Colors.TEXT,
                     anchor="w", justify="left", wraplength=740).pack(
            fill="x", padx=16, pady=(0, 12))

        # Редактор кода
        ctk.CTkLabel(self, text="Твой код:", font=Fonts.SMALL,
                     text_color=Colors.TEXT_MUTED, anchor="w").pack(fill="x")
        self.editor = ctk.CTkTextbox(self, font=Fonts.CODE, height=200,
                                     fg_color="#0d0f16", text_color="#d6e2ff",
                                     border_width=1, border_color=Colors.BORDER, wrap="none")
        self.editor.pack(fill="x", pady=(2, 8))
        self.editor.insert("1.0", sub(task.starter_code) or "# пиши код здесь\n")

        # Кнопки
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x")
        ctk.CTkButton(row, text="▶ Запустить", width=130, font=Fonts.BODY,
                      fg_color=Colors.SURFACE_2, hover_color=Colors.BORDER,
                      command=self._run).pack(side="left")
        ctk.CTkButton(row, text="✓ Проверить", width=130, font=Fonts.BODY,
                      fg_color=Colors.ACCENT, hover_color=Colors.ACCENT_HOV,
                      command=self._check).pack(side="left", padx=8)
        if task.hint:
            ctk.CTkButton(row, text="💡 Подсказка", width=120, font=Fonts.SMALL,
                          fg_color="transparent", hover_color=Colors.SURFACE_2,
                          text_color=Colors.WARNING,
                          command=lambda: self._show(sub(task.hint), Colors.WARNING)).pack(side="left")

        # Вывод
        self.output = ctk.CTkTextbox(self, font=Fonts.CODE_SM, height=120,
                                     fg_color="#0a0c12", text_color=Colors.TEXT_MUTED,
                                     border_width=1, border_color=Colors.BORDER, wrap="word")
        self.output.pack(fill="x", pady=(10, 0))
        self.output.insert("1.0", "Здесь появится результат ▸")
        self.output.configure(state="disabled")

    def _code(self):
        return self.editor.get("1.0", "end-1c")

    def _run(self):
        res = runner.run_python(self._code())
        out = res["stdout"] or ""
        if res["stderr"]:
            out += ("\n" if out else "") + "⚠ " + res["stderr"]
        self._show(out or "(пустой вывод)", Colors.TEXT)

    def _check(self):
        task = self.topic.practice[self.idx]
        expected = sub(task.expected_output)
        res = runner.check_output(self._code(), expected)
        if res["passed"]:
            db.mark_practice_done(self.parent_view.topic.id)
            self.parent_view.notify_progress()
            self._show("✅ Верно! Задача решена.\n\nВывод:\n" + res["stdout"], Colors.SUCCESS)
        elif res["stderr"]:
            self._show("❌ Ошибка выполнения:\n" + res["stderr"], Colors.ERROR)
        else:
            self._show(
                "❌ Не совпало с ожидаемым.\n\nОжидалось:\n"
                f"{expected}\n\nПолучилось:\n{res['stdout']}",
                Colors.ERROR,
            )

    def _show(self, text, color):
        self.output.configure(state="normal")
        self.output.delete("1.0", "end")
        self.output.insert("1.0", text)
        self.output.configure(state="disabled", text_color=color)

    def _next(self):
        self.idx += 1; self._render()

    def _prev(self):
        self.idx -= 1; self._render()


# ---------------------------------------------------------------- Тест
class TestPanel(ctk.CTkScrollableFrame):
    def __init__(self, master, parent_view):
        super().__init__(master, fg_color="transparent")
        self.parent_view = parent_view
        self.topic = None
        self.vars: list = []

    def load(self, topic):
        self.topic = topic
        self._render()

    def _render(self):
        for c in self.winfo_children():
            c.destroy()
        self.vars = []

        questions = self.topic.questions
        if not questions:
            ctk.CTkLabel(self, text="Вопросов пока нет 🙂", font=Fonts.BODY,
                         text_color=Colors.TEXT_MUTED).pack(pady=40)
            return

        for i, q in enumerate(questions):
            card = ctk.CTkFrame(self, fg_color=Colors.SURFACE, corner_radius=14)
            card.pack(fill="x", pady=8)
            ctk.CTkLabel(card, text=f"Вопрос {i + 1}", font=Fonts.SMALL,
                         text_color=Colors.ACCENT_2, anchor="w").pack(
                fill="x", padx=16, pady=(12, 0))
            ctk.CTkLabel(card, text=sub(q.text), font=Fonts.H2, text_color=Colors.TEXT,
                         anchor="w", justify="left", wraplength=740).pack(
                fill="x", padx=16, pady=(2, 10))

            if q.type == "output":
                var = ctk.StringVar()
                entry = ctk.CTkEntry(card, textvariable=var, font=Fonts.CODE,
                                     placeholder_text="что выведет код?",
                                     fg_color="#0d0f16", border_color=Colors.BORDER)
                entry.pack(fill="x", padx=16, pady=(0, 14))
                self.vars.append(("output", var))
            elif q.type == "truefalse":
                var = ctk.StringVar(value="")
                for label in ("Верно", "Неверно"):
                    ctk.CTkRadioButton(card, text=label, variable=var, value=label,
                                       font=Fonts.BODY, fg_color=Colors.ACCENT,
                                       hover_color=Colors.ACCENT_HOV).pack(
                        anchor="w", padx=20, pady=3)
                ctk.CTkFrame(card, height=6, fg_color="transparent").pack()
                self.vars.append(("truefalse", var))
            else:  # mcq
                var = ctk.StringVar(value="")
                for j, opt in enumerate(q.options):
                    ctk.CTkRadioButton(card, text=sub(opt), variable=var, value=str(j),
                                       font=Fonts.BODY, fg_color=Colors.ACCENT,
                                       hover_color=Colors.ACCENT_HOV).pack(
                        anchor="w", padx=20, pady=3)
                ctk.CTkFrame(card, height=6, fg_color="transparent").pack()
                self.vars.append(("mcq", var))

        self.submit_btn = ctk.CTkButton(
            self, text="Проверить тест", height=44, font=Fonts.H2,
            fg_color=Colors.ACCENT, hover_color=Colors.ACCENT_HOV, command=self._submit)
        self.submit_btn.pack(fill="x", pady=(12, 6))
        self.result_lbl = ctk.CTkLabel(self, text="", font=Fonts.H1, text_color=Colors.TEXT)
        self.result_lbl.pack(pady=4)

    def _submit(self):
        questions = self.topic.questions
        correct = 0
        for i, (q, (qtype, var)) in enumerate(zip(questions, self.vars)):
            ok = self._is_correct(q, qtype, var.get())
            if ok:
                correct += 1
            self._mark_card(i, ok, q)

        score = round(correct / len(questions) * 100)
        db.save_test_result(self.parent_view.topic.id, score)
        self.parent_view.notify_progress()

        color = Colors.SUCCESS if score >= 60 else Colors.ERROR
        verdict = "Отлично! Тема зачтена ✓" if score >= 60 else "Нужно повторить лекцию"
        self.result_lbl.configure(text=f"{score}% — {correct}/{len(questions)}. {verdict}",
                                  text_color=color)

    @staticmethod
    def _is_correct(q, qtype, answer: str) -> bool:
        if qtype == "mcq":
            return answer.isdigit() and int(answer) == q.correct
        if qtype == "truefalse":
            return (answer == "Верно") == bool(q.correct)
        if qtype == "output":
            def norm(s): return "\n".join(l.rstrip() for l in str(s).strip().splitlines())
            return norm(answer) == norm(sub(str(q.correct)))
        return False

    def _mark_card(self, i, ok, q):
        card = self.winfo_children()[i]
        card.configure(border_width=2,
                       border_color=Colors.SUCCESS if ok else Colors.ERROR)
        if q.explanation:
            ctk.CTkLabel(card, text=("✓ " if ok else "✗ ") + sub(q.explanation),
                         font=Fonts.SMALL,
                         text_color=Colors.SUCCESS if ok else Colors.ERROR,
                         anchor="w", justify="left", wraplength=740).pack(
                fill="x", padx=16, pady=(0, 12))
