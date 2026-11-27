
import tkinter as tk
import ast
import operator

BG = "#081629"
PANEL = "#102b4e"
BUTTON = "#193b60"
BLUE = "#278cff"
WHITE = "#ffffff"
MUTED = "#9bb5d1"

OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.USub: operator.neg,
}

def calculate(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in OPS:
        a = calculate(node.left)
        b = calculate(node.right)
        if isinstance(node.op, ast.Div) and b == 0:
            raise ZeroDivisionError
        return OPS[type(node.op)](a, b)
    if isinstance(node, ast.UnaryOp) and type(node.op) in OPS:
        return OPS[type(node.op)](calculate(node.operand))
    raise ValueError()

class Calculator:
    def __init__(self, root):
        self.root = root
        self.root.title("Labeeqs Cool Calc")
        self.root.geometry("390x600")
        self.root.minsize(330, 500)
        self.root.configure(bg=BG)

        self.expression = ""
        self.finished = False

        tk.Label(
            root, text="LABEEQS",
            bg=BG, fg=BLUE,
            font=("Segoe UI", 12, "bold")
        ).pack(anchor="w", padx=25, pady=(22, 0))

        tk.Label(
            root, text="Cool Calc",
            bg=BG, fg=WHITE,
            font=("Segoe UI", 25, "bold")
        ).pack(anchor="w", padx=25)

        screen = tk.Frame(root, bg=PANEL, padx=18, pady=20)
        screen.pack(fill="x", padx=18, pady=18)

        self.history = tk.Label(
            screen, text="Ready",
            bg=PANEL, fg=MUTED,
            font=("Segoe UI", 11), anchor="e"
        )
        self.history.pack(fill="x")

        self.display = tk.Label(
            screen, text="0",
            bg=PANEL, fg=WHITE,
            font=("Segoe UI", 34, "bold"),
            anchor="e"
        )
        self.display.pack(fill="x", pady=12)

        pad = tk.Frame(root, bg=BG)
        pad.pack(fill="both", expand=True, padx=15, pady=(0, 15))

        for i in range(4):
            pad.columnconfigure(i, weight=1)
        for i in range(5):
            pad.rowconfigure(i, weight=1)

        buttons = [
            ["AC", "DEL", "%", "÷"],
            ["7", "8", "9", "×"],
            ["4", "5", "6", "−"],
            ["1", "2", "3", "+"],
            ["±", "0", ".", "="]
        ]

        for r, row in enumerate(buttons):
            for c, value in enumerate(row):
                color = BLUE if value == "=" else (
                    "#24517d" if value in ["÷", "×", "−", "+"] else BUTTON
                )

                tk.Button(
                    pad,
                    text=value,
                    bg=color,
                    fg=WHITE,
                    activebackground="#55a1ff",
                    activeforeground=WHITE,
                    font=("Segoe UI", 17, "bold"),
                    relief="flat",
                    bd=0,
                    cursor="hand2",
                    command=lambda v=value: self.press(v)
                ).grid(
                    row=r, column=c,
                    sticky="nsew",
                    padx=5, pady=5,
                    ipady=9
                )

        root.bind("<Key>", self.keyboard)

    def update(self):
        self.display.config(text=self.expression or "0")

    def evaluate(self):
        exp = self.expression.replace("×", "*").replace("÷", "/").replace("−", "-")
        return calculate(ast.parse(exp, mode="eval").body)

    def press(self, value):
        if value == "AC":
            self.expression = ""
            self.history.config(text="Ready")
            self.finished = False

        elif value == "DEL":
            self.expression = self.expression[:-1]
            self.finished = False

        elif value == "=":
            self.equals()
            return

        elif value == "±":
            try:
                if self.expression:
                    self.expression = str(-self.evaluate())
            except Exception:
                pass
            self.finished = False

        elif value == "%":
            try:
                if self.expression:
                    self.expression = str(self.evaluate() / 100)
            except Exception:
                pass
            self.finished = False

        else:
            if self.finished and value not in ["+", "−", "×", "÷"]:
                self.expression = ""

            self.finished = False
            self.expression += {
                "×": "*",
                "÷": "/",
                "−": "-"
            }.get(value, value)

        self.update()

    def equals(self):
        if not self.expression:
            return

        old = self.expression.replace("*", "×").replace("/", "÷").replace("-", "−")

        try:
            result = self.evaluate()

            if isinstance(result, float) and result.is_integer():
                result = int(result)

            self.history.config(text=old + " =")
            self.expression = str(result)

        except ZeroDivisionError:
            self.expression = "Cannot divide by zero"

        except Exception:
            self.expression = "Error"

        self.finished = True
        self.update()

    def keyboard(self, event):
        if event.char in "0123456789.":
            self.press(event.char)
        elif event.char in "+-*/":
            self.press({
                "*": "×", "/": "÷", "-": "−"
            }.get(event.char, event.char))
        elif event.keysym == "Return":
            self.press("=")
        elif event.keysym == "BackSpace":
            self.press("DEL")
        elif event.keysym == "Escape":
            self.press("AC")


if __name__ == "__main__":
    root = tk.Tk()
    Calculator(root)
    root.mainloop()
