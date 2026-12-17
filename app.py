"""sortr - sort, dedupe, trim and shuffle lines of text."""
import json
import os
import random
import re
import sys
import tkinter as tk
from tkinter import ttk

NAME = "sortr"
OPS = ["Sort A-Z", "Sort Z-A", "Natural sort", "Reverse order", "Shuffle",
       "Unique (keep first)", "Trim whitespace", "Remove empty lines", "Sort by length"]


def config_dir():
    base = os.environ.get("APPDATA") if sys.platform.startswith("win") else None
    base = base or os.path.join(os.path.expanduser("~"), ".config")
    path = os.path.join(base, NAME)
    os.makedirs(path, exist_ok=True)
    return path


def natural_key(s):
    return [int(p) if p.isdigit() else p.lower() for p in re.split(r"(\d+)", s)]


def apply_op(lines, op, ignore_case=False, rng=None):
    """Apply one named operation to a list of lines and return a new list."""
    key = (lambda s: s.lower()) if ignore_case else None
    if op == "Sort A-Z":
        return sorted(lines, key=key)
    if op == "Sort Z-A":
        return sorted(lines, key=key, reverse=True)
    if op == "Natural sort":
        return sorted(lines, key=natural_key)
    if op == "Reverse order":
        return lines[::-1]
    if op == "Shuffle":
        out = list(lines)
        (rng or random).shuffle(out)
        return out
    if op == "Unique (keep first)":
        seen, out = set(), []
        for ln in lines:
            k = ln.lower() if ignore_case else ln
            if k not in seen:
                seen.add(k)
                out.append(ln)
        return out
    if op == "Trim whitespace":
        return [ln.strip() for ln in lines]
    if op == "Remove empty lines":
        return [ln for ln in lines if ln.strip()]
    if op == "Sort by length":
        return sorted(lines, key=len)
    raise ValueError("Unknown operation: %s" % op)


class App:
    def __init__(self, root):
        self.root = root
        root.title("sortr")
        self.path = os.path.join(config_dir(), "settings.json")
        cfg = self.load()
        self.case = tk.BooleanVar(value=cfg["ignore_case"])
        self.op = tk.StringVar(value=cfg["op"])
        self.status = tk.StringVar(value="Paste lines, choose an action, press Ctrl+Enter.")
        self.undo_stack = []
        self.build()
        root.protocol("WM_DELETE_WINDOW", self.close)

    def load(self):
        cfg = {"ignore_case": True, "op": OPS[0]}
        try:
            with open(self.path, encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data.get("ignore_case"), bool):
                cfg["ignore_case"] = data["ignore_case"]
            if data.get("op") in OPS:
                cfg["op"] = data["op"]
        except (OSError, ValueError):
            pass
        return cfg

    def close(self):
        try:
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump({"ignore_case": self.case.get(), "op": self.op.get()}, f)
        except OSError:
            pass
        self.root.destroy()

    def build(self):
        f = ttk.Frame(self.root, padding=10)
        f.pack(fill="both", expand=True)
        bar = ttk.Frame(f)
        bar.pack(fill="x")
        ttk.Combobox(bar, textvariable=self.op, values=OPS, state="readonly", width=22).pack(side="left")
        ttk.Button(bar, text="Apply (Ctrl+Enter)", command=self.apply).pack(side="left", padx=6)
        ttk.Button(bar, text="Undo (Ctrl+Z)", command=self.undo).pack(side="left")
        ttk.Button(bar, text="Copy all (Ctrl+Shift+C)", command=self.copy).pack(side="left", padx=6)
        ttk.Checkbutton(bar, text="Ignore case", variable=self.case).pack(side="left")
        quick = ttk.Frame(f)
        quick.pack(fill="x", pady=4)
        for label, op, hint in (("Sort", OPS[0], "F1"), ("Natural", OPS[2], "F2"),
                                ("Unique", OPS[5], "F3"), ("Trim", OPS[6], "F4")):
            ttk.Button(quick, text="%s (%s)" % (label, hint),
                       command=lambda o=op: self.run(o)).pack(side="left", padx=(0, 4))
        self.text = tk.Text(f, wrap="none", undo=False, width=60, height=20)
        ys = ttk.Scrollbar(f, command=self.text.yview)
        self.text.configure(yscrollcommand=ys.set)
        ys.pack(side="right", fill="y")
        self.text.pack(fill="both", expand=True)
        ttk.Label(self.root, textvariable=self.status, padding=(10, 2)).pack(anchor="w")
        r = self.root
        r.bind("<Control-Return>", lambda e: self.apply())
        r.bind("<Control-z>", lambda e: self.undo())
        r.bind("<Command-z>", lambda e: self.undo())
        r.bind("<Control-Shift-C>", lambda e: self.copy())
        for key, op in (("F1", OPS[0]), ("F2", OPS[2]), ("F3", OPS[5]), ("F4", OPS[6])):
            r.bind("<%s>" % key, lambda e, o=op: self.run(o))
        self.text.focus_set()

    def lines(self):
        data = self.text.get("1.0", "end-1c")
        return data.split("\n") if data else []

    def apply(self):
        self.run(self.op.get())

    def run(self, op):
        lines = self.lines()
        if not lines:
            self.status.set("Nothing to do: the text box is empty.")
            return
        try:
            result = apply_op(lines, op, self.case.get())
        except ValueError as exc:
            self.status.set(str(exc))
            return
        self.undo_stack.append("\n".join(lines))
        del self.undo_stack[:-50]
        self.text.delete("1.0", "end")
        self.text.insert("1.0", "\n".join(result))
        self.status.set("%s: %d lines in, %d lines out." % (op, len(lines), len(result)))

    def undo(self):
        if not self.undo_stack:
            self.status.set("Nothing to undo.")
            return "break"
        self.text.delete("1.0", "end")
        self.text.insert("1.0", self.undo_stack.pop())
        self.status.set("Undid last action.")
        return "break"

    def copy(self):
        data = self.text.get("1.0", "end-1c")
        self.root.clipboard_clear()
        self.root.clipboard_append(data)
        self.status.set("Copied %d lines." % len(self.lines()))


def main(_autoclose_ms=None):
    root = tk.Tk()
    App(root)
    if _autoclose_ms:
        root.after(_autoclose_ms, root.destroy)
    root.mainloop()


if __name__ == "__main__":
    main()
