import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
from functools import partial


class Interface:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Compiler + Schematic Modifier")
        self.root.geometry("900x600")
        self.root.configure(padx=15, pady=15)

        self.loaded_text = None
        self.compiled_text = None
        self.loaded_schem_path = None

        self.output_area = scrolledtext.ScrolledText(
            self.root, wrap=tk.WORD, font=("Courier New", 12), width=95, height=25
        )
        self.output_area.pack(side="bottom", fill=tk.BOTH, expand=True)

    def run_app(self, compile_func, schem_updater_class):

        def load_text_file():
            path = filedialog.askopenfilename(filetypes=[("Text files", "*.txt")])
            if not path:
                return
            try:
                with open(path, "r", encoding="utf-8") as file:
                    self.loaded_text = file.read()
                self.output_area.delete("1.0", tk.END)
                self.output_area.insert(tk.END, self.loaded_text)
                messagebox.showinfo("Success", "Text file loaded successfully!")
            except Exception as e:
                messagebox.showerror("Error", str(e))

        def execute_text():
            if not self.loaded_text:
                messagebox.showwarning("Warning", "First, load a text file.")
                return
            try:
                self.compiled_text = compile_func(self.loaded_text)
                self.output_area.delete("1.0", tk.END)
                self.output_area.insert(tk.END, self.compiled_text)
                messagebox.showinfo("Success", "Text compiled successfully!")
            except Exception as e:
                messagebox.showerror("Error", f"Compilation failed:\n{e}")

        def load_schem():
            path = filedialog.askopenfilename(filetypes=[("Schematic files", "*.schem")])
            if not path:
                return
            self.loaded_schem_path = path
            messagebox.showinfo("Success", f"Schematic loaded:\n{path}")

        def execute_schem():
            if not self.loaded_schem_path:
                messagebox.showwarning("Warning", "Load schematic first.")
                return
            if not self.compiled_text:
                messagebox.showwarning("Warning", "Compile text first.")
                return

            path_output = filedialog.asksaveasfilename(
                defaultextension=".schem",
                filetypes=[("Schematic files", "*.schem")]
            )
            if not path_output:
                return

            try:
                changer = schem_updater_class(self.loaded_schem_path, self.compiled_text)
                changer.change_from_interface(self.loaded_schem_path, self.compiled_text, path_output)
                messagebox.showinfo("Success", "New schematic saved successfully!")
            except Exception as e:
                messagebox.showerror("Error", str(e))

        button_frame = tk.Frame(self.root)
        button_frame.pack(fill="x", pady=20)

        btn_load_txt = tk.Button(button_frame, text="Input assembly", command=load_text_file, width=20)
        btn_compile = tk.Button(button_frame, text="Compile", command=execute_text, width=20)
        btn_load_schem = tk.Button(button_frame, text="Upload .schem", command=load_schem, width=20)
        btn_apply_schem = tk.Button(button_frame, text="Create changed .schem", command=execute_schem, width=25)

        btn_load_txt.grid(row=0, column=0, padx=5)
        btn_compile.grid(row=0, column=1, padx=5)
        btn_load_schem.grid(row=0, column=2, padx=5)
        btn_apply_schem.grid(row=0, column=3, padx=5)

        self.root.mainloop()
