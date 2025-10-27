import tkinter as tk
from tkinter import ttk, scrolledtext
import subprocess
import os
import sv_ttk # Importamos la librería del tema

class LexerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        
        # --- Configuración de la ventana principal ---
        self.title("Analizador Léxico FLEX)")
        self.geometry("1200x700") # Hacemos la ventana más ancha
        
        # Aplicamos el tema moderno
        sv_ttk.set_theme("dark")
        
        # --- Creación de los widgets ---
        self.create_widgets()

    def create_widgets(self):
        # Usamos un PanedWindow HORIZONTAL para dividir la ventana en dos columnas
        main_pane = ttk.PanedWindow(self, orient='horizontal')
        main_pane.pack(fill='both', expand=True, padx=10, pady=10)

        # --- Panel Izquierdo: Entrada de código ---
        code_frame = ttk.LabelFrame(main_pane, text="Código a Analizar", padding=10)
        main_pane.add(code_frame, weight=1) # El 'weight' define la proporción inicial

        self.code_input = scrolledtext.ScrolledText(code_frame, height=10, font=("Consolas", 12))
        self.code_input.pack(fill='both', expand=True)
        
        # --- Panel Derecho: Controles y Resultados ---
        right_panel = ttk.Frame(main_pane)
        main_pane.add(right_panel, weight=1)

        # --- Controles (Botones) ---
        controls_frame = ttk.Frame(right_panel)
        controls_frame.pack(fill='x', pady=(0, 5))
        
        self.analyze_btn = ttk.Button(controls_frame, text="Analizar", command=self.analyze)
        self.analyze_btn.pack(side='left', padx=(0, 5), expand=True, fill='x')
        
        self.clear_btn = ttk.Button(controls_frame, text="Limpiar", command=self.clear_ui)
        self.clear_btn.pack(side='left', padx=(5, 0), expand=True, fill='x')

        # --- Notebook para las pestañas de resultados ---
        self.notebook = ttk.Notebook(right_panel)
        self.notebook.pack(fill='both', expand=True)

        # Pestaña 1: Tabla de Tokens
        tokens_tab = ttk.Frame(self.notebook)
        self.notebook.add(tokens_tab, text='Tokens Detectados 📝')
        
        columns = ("#", "Tipo", "Lexema")
        self.tree = ttk.Treeview(tokens_tab, columns=columns, show='headings')
        self.tree.heading("#", text="#")
        self.tree.heading("Tipo", text="Tipo de Token")
        self.tree.heading("Lexema", text="Lexema")
        
        self.tree.column("#", width=50, anchor='center', stretch=False)
        self.tree.column("Tipo", width=150, anchor='w')
        self.tree.column("Lexema", width=300, anchor='w')

        # Scrollbar para la tabla
        scrollbar = ttk.Scrollbar(tokens_tab, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        
        scrollbar.pack(side='right', fill='y')
        self.tree.pack(fill='both', expand=True, side='left')

        # Pestaña 2: Salida y Errores
        output_tab = ttk.Frame(self.notebook)
        self.notebook.add(output_tab, text='Salida / Errores ❗')
        
        self.output_text = scrolledtext.ScrolledText(output_tab, font=("Consolas", 11), state='disabled', wrap=tk.WORD)
        self.output_text.pack(fill='both', expand=True)
    
    def _update_output_text(self, content):
        """Método auxiliar para escribir en el cuadro de texto de salida."""
        self.output_text.config(state='normal')
        self.output_text.delete("1.0", tk.END)
        self.output_text.insert(tk.END, content)
        self.output_text.config(state='disabled')

    def clear_ui(self):
        """Limpia todos los campos de entrada y salida."""
        self.code_input.delete("1.0", tk.END)
        for row in self.tree.get_children():
            self.tree.delete(row)
        self._update_output_text("")
        self.notebook.select(0)
        
    def analyze(self):
        """Ejecuta el analizador léxico."""
        code = self.code_input.get("1.0", tk.END).strip()
        
        for row in self.tree.get_children():
            self.tree.delete(row)
        self._update_output_text("")

        if not code:
            self._update_output_text("No hay código para analizar.")
            self.notebook.select(1)
            return

        self.analyze_btn.config(state='disabled', text="Analizando...")
        self.update_idletasks()

        try:
            lexer_path = os.path.join(os.getcwd(), "lexer.exe")
            result = subprocess.run(
                [lexer_path], input=code, capture_output=True, text=True, shell=True, check=False
            )

            if result.stderr:
                error_msg = f"Error del analizador:\n\n{result.stderr}"
                self._update_output_text(error_msg)
                self.output_text.tag_add("error", "1.0", "1.18")
                self.output_text.tag_config("error", foreground="red", font=("Consolas", 11, "bold"))
                self.notebook.select(1)
            else:
                lines = result.stdout.strip().split('\n')
                token_count = 0
                for i, line in enumerate(lines):
                    if '|' in line:
                        token_count += 1
                        tipo, lexema = line.split('|', 1)
                        self.tree.insert('', tk.END, values=(token_count, tipo.strip(), lexema.strip()))
                self.notebook.select(0)

        except FileNotFoundError:
            msg = f"Error: No se encontró el ejecutable 'lexer.exe' en la ruta:\n{os.getcwd()}"
            self._update_output_text(msg)
            self.notebook.select(1)
        except Exception as e:
            msg = f"Ocurrió un error inesperado al ejecutar el analizador:\n{e}"
            self._update_output_text(msg)
            self.notebook.select(1)
        finally:
            self.analyze_btn.config(state='normal', text="Analizar")

if __name__ == "__main__":
    app = LexerApp()
    app.mainloop()