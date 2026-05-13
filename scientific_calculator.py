import tkinter as tk
from tkinter import ttk, messagebox
import math
import matplotlib.pyplot as plt
import matplotlib.backends.backend_tkagg as tkagg
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np
import re

# ─────────────────────────────────────────────
#  COLOR THEME  (dark sci-fi palette)
# ─────────────────────────────────────────────
BG_DARK    = "#0d1117"
BG_PANEL   = "#161b22"
BG_DISPLAY = "#0a0e14"
BG_GRAPH   = "#0d1117"

BTN_NUM    = "#1c2333"
BTN_OP     = "#1f3a5f"
BTN_SCI    = "#1a2d1a"
BTN_SPEC   = "#3a1a1a"
BTN_EQUALS = "#0d4a8a"
BTN_GRAPH  = "#2d0d4a"

HOVER_NUM  = "#2d3748"
HOVER_OP   = "#2a4f7a"
HOVER_SCI  = "#253d25"
HOVER_SPEC = "#4a2525"
HOVER_EQ   = "#1a5fa0"
HOVER_GR   = "#3d1a5f"

FG_WHITE   = "#e6edf3"
FG_CYAN    = "#58a6ff"
FG_GREEN   = "#3fb950"
FG_ORANGE  = "#f0883e"
FG_RED     = "#f85149"
FG_PURPLE  = "#bc8cff"
FG_YELLOW  = "#e3b341"

FONT_DISP  = ("Courier New", 26, "bold")
FONT_EXPR  = ("Courier New", 11)
FONT_BTN   = ("Courier New", 11, "bold")
FONT_SCI   = ("Courier New", 9, "bold")
FONT_TITLE = ("Courier New", 13, "bold")


# ─────────────────────────────────────────────
#  CALCULATOR ENGINE
# ─────────────────────────────────────────────
class CalcEngine:
    def __init__(self):
        self.reset()

    def reset(self):
        self.expression = ""
        self.display_val = "0"
        self.just_evaluated = False
        self.memory = 0.0
        self.history = []
        self.ans = 0.0

    def safe_eval(self, expr):
        """Evaluate expression safely with math functions available."""
        safe_dict = {
            "sin": math.sin, "cos": math.cos, "tan": math.tan,
            "asin": math.asin, "acos": math.acos, "atan": math.atan,
            "sinh": math.sinh, "cosh": math.cosh, "tanh": math.tanh,
            "log": math.log10, "ln": math.log, "log2": math.log2,
            "sqrt": math.sqrt, "exp": math.exp, "abs": abs,
            "factorial": math.factorial, "ceil": math.ceil, "floor": math.floor,
            "pi": math.pi, "e": math.e, "ans": self.ans,
            "pow": pow, "round": round,
        }
        # Replace ^ with ** for power
        expr = expr.replace("^", "**")
        # Replace π and e symbols
        expr = expr.replace("π", str(math.pi)).replace("℮", str(math.e))
        # Replace degree trig: sind, cosd, tand
        expr = re.sub(r'sind\(([^)]+)\)', r'sin((\1)*3.14159265358979/180)', expr)
        expr = re.sub(r'cosd\(([^)]+)\)', r'cos((\1)*3.14159265358979/180)', expr)
        expr = re.sub(r'tand\(([^)]+)\)', r'tan((\1)*3.14159265358979/180)', expr)
        result = eval(expr, {"__builtins__": {}}, safe_dict)
        return result


# ─────────────────────────────────────────────
#  MAIN APPLICATION
# ─────────────────────────────────────────────
class ScientificCalculator(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Scientific Calculator")
        self.resizable(False, False)
        self.configure(bg=BG_DARK)

        self.engine = CalcEngine()
        self.angle_mode = tk.StringVar(value="RAD")  # RAD or DEG
        self.graph_visible = False

        self._build_ui()
        self._bind_keyboard()

    # ──────────────────────────────────────────
    #  UI BUILDER
    # ──────────────────────────────────────────
    def _build_ui(self):
        # ── Title bar ──────────────────────────
        title_bar = tk.Frame(self, bg=BG_PANEL, pady=6)
        title_bar.pack(fill="x")
        tk.Label(title_bar, text="⚛  SCIENTIFIC CALCULATOR", font=FONT_TITLE,
                 bg=BG_PANEL, fg=FG_CYAN).pack(side="left", padx=14)

        # Angle mode toggle
        mode_frame = tk.Frame(title_bar, bg=BG_PANEL)
        mode_frame.pack(side="right", padx=14)
        for mode in ("RAD", "DEG"):
            rb = tk.Radiobutton(mode_frame, text=mode, variable=self.angle_mode,
                                value=mode, font=("Courier New", 9, "bold"),
                                bg=BG_PANEL, fg=FG_YELLOW, selectcolor=BG_DARK,
                                activebackground=BG_PANEL, activeforeground=FG_YELLOW,
                                indicatoron=0, relief="flat", padx=6, pady=2,
                                cursor="hand2")
            rb.pack(side="left", padx=2)

        # ── Display ────────────────────────────
        disp_frame = tk.Frame(self, bg=BG_DISPLAY, padx=12, pady=10)
        disp_frame.pack(fill="x", padx=8, pady=(6, 0))

        self.expr_label = tk.Label(disp_frame, text="", font=FONT_EXPR,
                                   bg=BG_DISPLAY, fg="#8b949e", anchor="e",
                                   width=34)
        self.expr_label.pack(fill="x")

        self.disp_label = tk.Label(disp_frame, text="0", font=FONT_DISP,
                                   bg=BG_DISPLAY, fg=FG_WHITE, anchor="e",
                                   width=18)
        self.disp_label.pack(fill="x")

        # Memory & Ans info
        info_frame = tk.Frame(disp_frame, bg=BG_DISPLAY)
        info_frame.pack(fill="x")
        self.mem_label = tk.Label(info_frame, text="M: 0", font=("Courier New", 8),
                                  bg=BG_DISPLAY, fg="#484f58")
        self.mem_label.pack(side="left")
        self.ans_label = tk.Label(info_frame, text="ANS: 0", font=("Courier New", 8),
                                  bg=BG_DISPLAY, fg="#484f58")
        self.ans_label.pack(side="right")

        # ── Button grid ────────────────────────
        btn_outer = tk.Frame(self, bg=BG_DARK, padx=8, pady=8)
        btn_outer.pack()

        self._create_buttons(btn_outer)

        # ── Graph section (hidden initially) ───
        self.graph_frame = tk.Frame(self, bg=BG_GRAPH)

    # ──────────────────────────────────────────
    #  BUTTON LAYOUT
    # ──────────────────────────────────────────
    def _create_buttons(self, parent):
        # Each entry: (label, col, row, colspan, bg, hover, fg, command)
        layout = [
            # Row 0 – Memory & special
            ("MC",    0, 0, 1, BTN_SPEC, HOVER_SPEC, FG_RED,    lambda: self._mem("MC")),
            ("MR",    1, 0, 1, BTN_SPEC, HOVER_SPEC, FG_RED,    lambda: self._mem("MR")),
            ("M+",    2, 0, 1, BTN_SPEC, HOVER_SPEC, FG_ORANGE, lambda: self._mem("M+")),
            ("M−",    3, 0, 1, BTN_SPEC, HOVER_SPEC, FG_ORANGE, lambda: self._mem("M-")),
            ("MS",    4, 0, 1, BTN_SPEC, HOVER_SPEC, FG_ORANGE, lambda: self._mem("MS")),
            ("ANS",   5, 0, 1, BTN_SPEC, HOVER_SPEC, FG_YELLOW, lambda: self._insert("ans")),
            ("C",     6, 0, 1, BTN_SPEC, HOVER_SPEC, FG_RED,    lambda: self._clear()),
            ("⌫",    7, 0, 1, BTN_SPEC, HOVER_SPEC, FG_RED,    lambda: self._backspace()),

            # Row 1 – Scientific functions
            ("sin",   0, 1, 1, BTN_SCI, HOVER_SCI, FG_GREEN,  lambda: self._sci_func("sin(")),
            ("cos",   1, 1, 1, BTN_SCI, HOVER_SCI, FG_GREEN,  lambda: self._sci_func("cos(")),
            ("tan",   2, 1, 1, BTN_SCI, HOVER_SCI, FG_GREEN,  lambda: self._sci_func("tan(")),
            ("asin",  3, 1, 1, BTN_SCI, HOVER_SCI, FG_GREEN,  lambda: self._sci_func("asin(")),
            ("acos",  4, 1, 1, BTN_SCI, HOVER_SCI, FG_GREEN,  lambda: self._sci_func("acos(")),
            ("atan",  5, 1, 1, BTN_SCI, HOVER_SCI, FG_GREEN,  lambda: self._sci_func("atan(")),
            ("xʸ",   6, 1, 1, BTN_SCI, HOVER_SCI, FG_CYAN,   lambda: self._insert("**")),
            ("x²",   7, 1, 1, BTN_SCI, HOVER_SCI, FG_CYAN,   lambda: self._insert("**2")),

            # Row 2 – More scientific
            ("log",   0, 2, 1, BTN_SCI, HOVER_SCI, FG_GREEN,  lambda: self._sci_func("log(")),
            ("ln",    1, 2, 1, BTN_SCI, HOVER_SCI, FG_GREEN,  lambda: self._sci_func("ln(")),
            ("log₂",  2, 2, 1, BTN_SCI, HOVER_SCI, FG_GREEN,  lambda: self._sci_func("log2(")),
            ("√",     3, 2, 1, BTN_SCI, HOVER_SCI, FG_CYAN,   lambda: self._sci_func("sqrt(")),
            ("∛",     4, 2, 1, BTN_SCI, HOVER_SCI, FG_CYAN,   lambda: self._insert("**(1/3)")),
            ("exp",   5, 2, 1, BTN_SCI, HOVER_SCI, FG_GREEN,  lambda: self._sci_func("exp(")),
            ("n!",    6, 2, 1, BTN_SCI, HOVER_SCI, FG_PURPLE, lambda: self._sci_func("factorial(")),
            ("abs",   7, 2, 1, BTN_SCI, HOVER_SCI, FG_PURPLE, lambda: self._sci_func("abs(")),

            # Row 3 – Constants & brackets
            ("π",     0, 3, 1, BTN_SCI, HOVER_SCI, FG_YELLOW, lambda: self._insert("pi")),
            ("e",     1, 3, 1, BTN_SCI, HOVER_SCI, FG_YELLOW, lambda: self._insert("e")),
            ("(",     2, 3, 1, BTN_OP,  HOVER_OP,  FG_CYAN,   lambda: self._insert("(")),
            (")",     3, 3, 1, BTN_OP,  HOVER_OP,  FG_CYAN,   lambda: self._insert(")")),
            ("%",     4, 3, 1, BTN_OP,  HOVER_OP,  FG_ORANGE, lambda: self._insert("%")),
            ("1/x",   5, 3, 1, BTN_SCI, HOVER_SCI, FG_PURPLE, lambda: self._insert("**(-1)")),
            ("ceil",  6, 3, 1, BTN_SCI, HOVER_SCI, FG_PURPLE, lambda: self._sci_func("ceil(")),
            ("floor", 7, 3, 1, BTN_SCI, HOVER_SCI, FG_PURPLE, lambda: self._sci_func("floor(")),

            # Row 4 – Numbers + ops
            ("7",  0, 4, 1, BTN_NUM, HOVER_NUM, FG_WHITE,  lambda: self._insert("7")),
            ("8",  1, 4, 1, BTN_NUM, HOVER_NUM, FG_WHITE,  lambda: self._insert("8")),
            ("9",  2, 4, 1, BTN_NUM, HOVER_NUM, FG_WHITE,  lambda: self._insert("9")),
            ("÷",  3, 4, 1, BTN_OP,  HOVER_OP,  FG_ORANGE, lambda: self._insert("/")),
            ("sinh",4,4, 1, BTN_SCI, HOVER_SCI, FG_GREEN,  lambda: self._sci_func("sinh(")),
            ("cosh",5,4, 1, BTN_SCI, HOVER_SCI, FG_GREEN,  lambda: self._sci_func("cosh(")),
            ("tanh",6,4, 1, BTN_SCI, HOVER_SCI, FG_GREEN,  lambda: self._sci_func("tanh(")),
            ("EE",  7, 4, 1, BTN_SCI, HOVER_SCI, FG_CYAN,   lambda: self._insert("e")),

            # Row 5
            ("4",  0, 5, 1, BTN_NUM, HOVER_NUM, FG_WHITE,  lambda: self._insert("4")),
            ("5",  1, 5, 1, BTN_NUM, HOVER_NUM, FG_WHITE,  lambda: self._insert("5")),
            ("6",  2, 5, 1, BTN_NUM, HOVER_NUM, FG_WHITE,  lambda: self._insert("6")),
            ("×",  3, 5, 1, BTN_OP,  HOVER_OP,  FG_ORANGE, lambda: self._insert("*")),
            ("x³", 4, 5, 1, BTN_SCI, HOVER_SCI, FG_CYAN,   lambda: self._insert("**3")),
            ("²√x",5, 5, 1, BTN_SCI, HOVER_SCI, FG_CYAN,   lambda: self._insert("**0.5")),
            ("³√x",6, 5, 1, BTN_SCI, HOVER_SCI, FG_CYAN,   lambda: self._insert("**(1/3)")),
            ("10ˣ",7, 5, 1, BTN_SCI, HOVER_SCI, FG_PURPLE, lambda: self._insert("10**")),

            # Row 6
            ("1",  0, 6, 1, BTN_NUM, HOVER_NUM, FG_WHITE,  lambda: self._insert("1")),
            ("2",  1, 6, 1, BTN_NUM, HOVER_NUM, FG_WHITE,  lambda: self._insert("2")),
            ("3",  2, 6, 1, BTN_NUM, HOVER_NUM, FG_WHITE,  lambda: self._insert("3")),
            ("−",  3, 6, 1, BTN_OP,  HOVER_OP,  FG_ORANGE, lambda: self._insert("-")),
            ("eˣ", 4, 6, 1, BTN_SCI, HOVER_SCI, FG_GREEN,  lambda: self._sci_func("exp(")),
            ("2ˣ", 5, 6, 1, BTN_SCI, HOVER_SCI, FG_GREEN,  lambda: self._insert("2**")),
            ("mod",6, 6, 1, BTN_SCI, HOVER_SCI, FG_PURPLE, lambda: self._insert("%")),
            ("int",7, 6, 1, BTN_SCI, HOVER_SCI, FG_PURPLE, lambda: self._sci_func("int(")),

            # Row 7
            ("0",  0, 7, 2, BTN_NUM, HOVER_NUM, FG_WHITE,  lambda: self._insert("0")),
            (".",  2, 7, 1, BTN_NUM, HOVER_NUM, FG_CYAN,   lambda: self._insert(".")),
            ("+",  3, 7, 1, BTN_OP,  HOVER_OP,  FG_ORANGE, lambda: self._insert("+")),
            ("=",  4, 7, 2, BTN_EQUALS, HOVER_EQ, FG_WHITE, lambda: self._evaluate()),

            # Graph button (full width)
            ("📈  PLOT GRAPH",  0, 8, 6, BTN_GRAPH, HOVER_GR, FG_PURPLE, self._toggle_graph),
            ("HIST",            6, 8, 1, BTN_SPEC,  HOVER_SPEC, FG_CYAN,  self._show_history),
            ("CLR ALL",         7, 8, 1, BTN_SPEC,  HOVER_SPEC, FG_RED,   self._clear_all),
        ]

        self.buttons = {}
        for item in layout:
            lbl, col, row, span, bg, hov, fg, cmd = item
            font = FONT_SCI if len(lbl) >= 4 else FONT_BTN
            btn = tk.Button(parent, text=lbl, font=font,
                            bg=bg, fg=fg, activebackground=hov,
                            activeforeground=fg, relief="flat",
                            bd=0, padx=0, pady=8, cursor="hand2",
                            command=cmd)
            btn.grid(row=row, column=col, columnspan=span,
                     padx=2, pady=2, sticky="nsew", ipadx=2)
            btn.bind("<Enter>", lambda e, b=btn, h=hov: b.config(bg=h))
            btn.bind("<Leave>", lambda e, b=btn, ob=bg: b.config(bg=ob))
            self.buttons[lbl] = btn

        # Make columns equal width
        for c in range(8):
            parent.columnconfigure(c, weight=1, minsize=64)

    # ──────────────────────────────────────────
    #  DISPLAY HELPERS
    # ──────────────────────────────────────────
    def _refresh_display(self):
        text = self.engine.display_val
        # Truncate if too long
        if len(text) > 20:
            text = text[:20] + "…"
        self.disp_label.config(text=text)
        self.expr_label.config(text=self.engine.expression[-42:] if self.engine.expression else "")
        self.mem_label.config(text=f"M: {self.engine.memory}")
        self.ans_label.config(text=f"ANS: {self.engine.ans}")

    # ──────────────────────────────────────────
    #  INPUT HANDLERS
    # ──────────────────────────────────────────
    def _insert(self, value):
        if self.engine.just_evaluated:
            if value in "0123456789.":
                self.engine.expression = ""
            self.engine.just_evaluated = False

        self.engine.expression += str(value)
        self.engine.display_val = self.engine.expression
        self._refresh_display()

    def _sci_func(self, func):
        if self.engine.just_evaluated:
            self.engine.just_evaluated = False
        # If in DEG mode, wrap trig functions
        if self.angle_mode.get() == "DEG" and func in ("sin(", "cos(", "tan("):
            func = func.replace("sin(", "sind(").replace("cos(", "cosd(").replace("tan(", "tand(")
        self.engine.expression += func
        self.engine.display_val = self.engine.expression
        self._refresh_display()

    def _clear(self):
        self.engine.expression = ""
        self.engine.display_val = "0"
        self.engine.just_evaluated = False
        self._refresh_display()

    def _clear_all(self):
        self.engine.reset()
        self._refresh_display()

    def _backspace(self):
        if self.engine.just_evaluated:
            self._clear()
            return
        expr = self.engine.expression
        if expr:
            self.engine.expression = expr[:-1]
            self.engine.display_val = self.engine.expression or "0"
            self._refresh_display()

    def _evaluate(self):
        expr = self.engine.expression
        if not expr:
            return
        try:
            result = self.engine.safe_eval(expr)
            # Format result
            if isinstance(result, float):
                if result == int(result) and abs(result) < 1e15:
                    result_str = str(int(result))
                else:
                    result_str = f"{result:.10g}"
            else:
                result_str = str(result)
            self.engine.history.append(f"{expr} = {result_str}")
            self.engine.ans = result
            self.engine.display_val = result_str
            self.engine.expression = result_str
            self.engine.just_evaluated = True
            self._refresh_display()
        except ZeroDivisionError:
            self.engine.display_val = "DIV/0 ERROR"
            self.disp_label.config(fg=FG_RED)
            self.after(1500, lambda: self.disp_label.config(fg=FG_WHITE))
            self.engine.expression = ""
        except Exception as ex:
            self.engine.display_val = "SYNTAX ERROR"
            self.disp_label.config(fg=FG_RED)
            self.after(1500, lambda: self.disp_label.config(fg=FG_WHITE))
            self.engine.expression = ""
            self._refresh_display()

    # ──────────────────────────────────────────
    #  MEMORY
    # ──────────────────────────────────────────
    def _mem(self, op):
        try:
            val = float(self.engine.display_val)
        except:
            val = 0.0
        if op == "MC":
            self.engine.memory = 0.0
        elif op == "MR":
            self.engine.expression = str(self.engine.memory)
            self.engine.display_val = self.engine.expression
        elif op == "M+":
            self.engine.memory += val
        elif op == "M-":
            self.engine.memory -= val
        elif op == "MS":
            self.engine.memory = val
        self._refresh_display()

    # ──────────────────────────────────────────
    #  HISTORY POPUP
    # ──────────────────────────────────────────
    def _show_history(self):
        win = tk.Toplevel(self)
        win.title("Calculation History")
        win.configure(bg=BG_PANEL)
        win.geometry("340x320")
        tk.Label(win, text="HISTORY", font=FONT_TITLE, bg=BG_PANEL, fg=FG_CYAN).pack(pady=8)
        lb = tk.Listbox(win, font=("Courier New", 10), bg=BG_DISPLAY,
                        fg=FG_WHITE, selectbackground=BTN_OP, relief="flat",
                        borderwidth=0, highlightthickness=0)
        lb.pack(fill="both", expand=True, padx=8, pady=4)
        for h in reversed(self.engine.history[-30:]):
            lb.insert(tk.END, h)
        def use_selected():
            sel = lb.curselection()
            if sel:
                entry = lb.get(sel[0])
                val = entry.split("=")[-1].strip()
                self.engine.expression = val
                self.engine.display_val = val
                self._refresh_display()
                win.destroy()
        tk.Button(win, text="USE RESULT", font=FONT_BTN, bg=BTN_OP, fg=FG_CYAN,
                  relief="flat", command=use_selected, cursor="hand2").pack(pady=6)

    # ──────────────────────────────────────────
    #  GRAPH
    # ──────────────────────────────────────────
    def _toggle_graph(self):
        if self.graph_visible:
            self.graph_frame.pack_forget()
            self.graph_visible = False
            self.buttons["📈  PLOT GRAPH"].config(text="📈  PLOT GRAPH", bg=BTN_GRAPH)
        else:
            self._build_graph_panel()
            self.graph_frame.pack(fill="both", padx=8, pady=(0, 8))
            self.graph_visible = True
            self.buttons["📈  PLOT GRAPH"].config(text="▲  HIDE GRAPH", bg=HOVER_GR)

    def _build_graph_panel(self):
        # Clear previous content
        for w in self.graph_frame.winfo_children():
            w.destroy()

        ctrl = tk.Frame(self.graph_frame, bg=BG_PANEL, pady=6)
        ctrl.pack(fill="x")

        tk.Label(ctrl, text="f(x) =", font=("Courier New", 11, "bold"),
                 bg=BG_PANEL, fg=FG_CYAN).pack(side="left", padx=(8, 4))

        self.func_entry = tk.Entry(ctrl, font=("Courier New", 11), width=28,
                                   bg=BG_DISPLAY, fg=FG_WHITE, insertbackground=FG_CYAN,
                                   relief="flat", bd=4)
        self.func_entry.insert(0, "sin(x)")
        self.func_entry.pack(side="left", padx=4)

        # x range
        tk.Label(ctrl, text="x:", font=("Courier New", 9), bg=BG_PANEL, fg="#8b949e").pack(side="left", padx=(8,2))
        self.xmin_entry = tk.Entry(ctrl, font=("Courier New", 9), width=5,
                                   bg=BG_DISPLAY, fg=FG_WHITE, insertbackground=FG_CYAN,
                                   relief="flat", bd=2)
        self.xmin_entry.insert(0, "-10")
        self.xmin_entry.pack(side="left", padx=1)
        tk.Label(ctrl, text="to", font=("Courier New", 9), bg=BG_PANEL, fg="#8b949e").pack(side="left", padx=2)
        self.xmax_entry = tk.Entry(ctrl, font=("Courier New", 9), width=5,
                                   bg=BG_DISPLAY, fg=FG_WHITE, insertbackground=FG_CYAN,
                                   relief="flat", bd=2)
        self.xmax_entry.insert(0, "10")
        self.xmax_entry.pack(side="left", padx=1)

        tk.Button(ctrl, text="PLOT", font=FONT_BTN, bg=BTN_GRAPH, fg=FG_PURPLE,
                  activebackground=HOVER_GR, relief="flat", padx=10,
                  cursor="hand2", command=self._plot).pack(side="left", padx=8)

        tk.Button(ctrl, text="CLEAR", font=FONT_BTN, bg=BTN_SPEC, fg=FG_RED,
                  activebackground=HOVER_SPEC, relief="flat", padx=6,
                  cursor="hand2", command=self._clear_plot).pack(side="left")

        # Second function
        tk.Label(ctrl, text="g(x)=", font=("Courier New", 9),
                 bg=BG_PANEL, fg=FG_ORANGE).pack(side="left", padx=(10, 2))
        self.func2_entry = tk.Entry(ctrl, font=("Courier New", 9), width=14,
                                    bg=BG_DISPLAY, fg=FG_WHITE, insertbackground=FG_CYAN,
                                    relief="flat", bd=2)
        self.func2_entry.insert(0, "")
        self.func2_entry.pack(side="left", padx=2)

        # Matplotlib figure
        self.fig, self.ax = plt.subplots(figsize=(7.8, 3.5), facecolor=BG_GRAPH)
        self.ax.set_facecolor("#0a0e14")
        self.ax.tick_params(colors="#8b949e", labelsize=8)
        for spine in self.ax.spines.values():
            spine.set_edgecolor("#30363d")
        self.ax.grid(True, color="#21262d", linewidth=0.6, linestyle="--")
        self.ax.set_title("Graph", color=FG_CYAN, fontsize=9, fontfamily="monospace")

        self.canvas = FigureCanvasTkAgg(self.fig, master=self.graph_frame)
        self.canvas.get_tk_widget().pack(fill="both", expand=True, padx=4, pady=4)
        self._plot()

    def _plot(self):
        if not hasattr(self, "ax"):
            return
        self.ax.cla()
        self.ax.set_facecolor("#0a0e14")
        self.ax.tick_params(colors="#8b949e", labelsize=8)
        for spine in self.ax.spines.values():
            spine.set_edgecolor("#30363d")
        self.ax.grid(True, color="#21262d", linewidth=0.6, linestyle="--")
        self.ax.axhline(0, color="#30363d", linewidth=0.8)
        self.ax.axvline(0, color="#30363d", linewidth=0.8)

        try:
            xmin = float(self.xmin_entry.get())
            xmax = float(self.xmax_entry.get())
        except:
            xmin, xmax = -10, 10

        x = np.linspace(xmin, xmax, 1200)
        expr1 = self.func_entry.get().strip()
        expr2 = self.func2_entry.get().strip()

        safe_dict = {
            "sin": np.sin, "cos": np.cos, "tan": np.tan,
            "asin": np.arcsin, "acos": np.arccos, "atan": np.arctan,
            "sinh": np.sinh, "cosh": np.cosh, "tanh": np.tanh,
            "log": np.log10, "ln": np.log, "log2": np.log2,
            "sqrt": np.sqrt, "exp": np.exp, "abs": np.abs,
            "pi": math.pi, "e": math.e, "x": x,
        }

        plotted = False
        if expr1:
            try:
                e1 = expr1.replace("^", "**")
                y1 = eval(e1, {"__builtins__": {}}, safe_dict)
                y1 = np.where(np.abs(y1) > 1e10, np.nan, y1)
                self.ax.plot(x, y1, color=FG_CYAN, linewidth=1.8,
                             label=f"f(x) = {expr1}")
                plotted = True
            except Exception as ex:
                self.ax.text(0.5, 0.5, f"f(x) Error: {ex}", transform=self.ax.transAxes,
                             color=FG_RED, ha="center", fontsize=8)

        if expr2:
            try:
                e2 = expr2.replace("^", "**")
                y2 = eval(e2, {"__builtins__": {}}, safe_dict)
                y2 = np.where(np.abs(y2) > 1e10, np.nan, y2)
                self.ax.plot(x, y2, color=FG_ORANGE, linewidth=1.8,
                             label=f"g(x) = {expr2}")
                plotted = True
            except Exception as ex:
                self.ax.text(0.5, 0.4, f"g(x) Error: {ex}", transform=self.ax.transAxes,
                             color=FG_RED, ha="center", fontsize=8)

        if plotted:
            legend = self.ax.legend(facecolor=BG_PANEL, edgecolor="#30363d",
                                    labelcolor=FG_WHITE, fontsize=8)

        self.ax.set_title(f"y = {expr1}" + (f",  y = {expr2}" if expr2 else ""),
                          color=FG_CYAN, fontsize=9, fontfamily="monospace")
        self.canvas.draw()

    def _clear_plot(self):
        if hasattr(self, "ax"):
            self.ax.cla()
            self.ax.set_facecolor("#0a0e14")
            self.ax.tick_params(colors="#8b949e", labelsize=8)
            for spine in self.ax.spines.values():
                spine.set_edgecolor("#30363d")
            self.ax.grid(True, color="#21262d", linewidth=0.6, linestyle="--")
            self.canvas.draw()

    # ──────────────────────────────────────────
    #  KEYBOARD BINDING
    # ──────────────────────────────────────────
    def _bind_keyboard(self):
        self.bind("<Key>", self._key_press)
        self.bind("<Return>",    lambda e: self._evaluate())
        self.bind("<BackSpace>", lambda e: self._backspace())
        self.bind("<Escape>",    lambda e: self._clear())

    def _key_press(self, event):
        char = event.char
        allowed = "0123456789.+-*/()^%"
        if char in allowed:
            self._insert(char)


# ─────────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────────
if __name__ == "__main__":
    app = ScientificCalculator()
    app.mainloop()