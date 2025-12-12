import tkinter as tk
from tkinter import filedialog, messagebox, font

class EditorNotas(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Editor de Notas")
        self.geometry("600x400")
        
        # Fuente predeterminada
        self.font_family = "Courier"
        self.font_size = 12
        
        # Crear frame principal para contenedor de numeros y texto
        main_frame = tk.Frame(self)
        main_frame.pack(expand=True, fill=tk.BOTH)
        
        # Crear frame para numeros de linea
        self.line_numbers_frame = tk.Frame(main_frame, width=50)
        self.line_numbers_frame.pack(side=tk.LEFT, fill=tk.Y)
        
        # Canvas para numeros de linea
        self.line_numbers = tk.Canvas(self.line_numbers_frame, width=50, bg='#f0f0f0')
        self.line_numbers.pack(side=tk.LEFT, fill=tk.Y)
        
        # Scrollbar vertical
        self.scrollbar = tk.Scrollbar(main_frame)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Crear area de texto con scrollbar
        self.text_area = tk.Text(
            main_frame, 
            yscrollcommand=self.sync_scroll,
            wrap=tk.NONE,
            font=(self.font_family, self.font_size)
        )
        self.text_area.pack(side=tk.LEFT, expand=True, fill=tk.BOTH)
        self.scrollbar.config(command=self.on_scroll)
        
        # Vincular eventos
        self.text_area.bind('<KeyRelease>', self.on_text_change)
        self.text_area.bind('<Button-1>', self.on_text_change)
        self.text_area.bind('<Configure>', self.update_line_numbers)
        # Windows usa MouseWheel, Linux/Mac usan Button-4 y Button-5
        self.text_area.bind('<MouseWheel>', lambda e: self.on_mousewheel(e))
        self.line_numbers.bind('<MouseWheel>', lambda e: self.on_mousewheel(e))
        
        # Crear menu
        self.crear_menu()
        
        # Actualizar numeros de linea inicialmente
        self.update_line_numbers()

    def crear_menu(self):
        menubar = tk.Menu(self)            
        filemenu = tk.Menu(menubar, tearoff=0)
        filemenu.add_command(label="Abrir", command=self.abrir_archivo)    
        filemenu.add_command(label="Guardar", command=self.guardar_archivo)
        filemenu.add_separator()
        filemenu.add_command(label="Salir", command=self.quit)
        menubar.add_cascade(label="Archivo", menu=filemenu)
        
        # Menu de formato
        formatmenu = tk.Menu(menubar, tearoff=0)
        formatmenu.add_command(label="Cambiar fuente", command=self.cambiar_fuente)
        menubar.add_cascade(label="Formato", menu=formatmenu)
        
        self.config(menu=menubar)

    def update_line_numbers(self, event=None):
        """Actualiza los números de línea"""
        self.line_numbers.delete("all")
        i = self.text_area.index("@0,0")
        while True:
            dline = self.text_area.dlineinfo(i)
            if dline is None:
                break
            y = dline[1]
            linenum = str(i).split(".")[0]
            self.line_numbers.create_text(
                2, y, anchor="nw", text=linenum,
                font=(self.font_family, self.font_size),
                fill="#666666"
            )
            i = self.text_area.index(f"{i}+1line")
    
    def on_text_change(self, event=None):
        """Se llama cuando el texto cambia"""
        self.update_line_numbers()
    
    def sync_scroll(self, *args):
        """Sincroniza la scrollbar con los números de línea"""
        self.scrollbar.set(*args)
        self.update_line_numbers()
    
    def on_scroll(self, *args):
        """Maneja el scroll desde la scrollbar"""
        self.text_area.yview(*args)
        self.update_line_numbers()
    
    def on_mousewheel(self, event):
        """Maneja el scroll del mouse"""
        self.text_area.yview_scroll(int(-1 * (event.delta / 120)), "units")
        self.update_line_numbers()
    
    def cambiar_fuente(self):
        """Abre un diálogo para cambiar la fuente"""
        # Crear ventana de selección de fuente
        font_window = tk.Toplevel(self)
        font_window.title("Cambiar Fuente")
        font_window.geometry("400x300")
        font_window.transient(self)
        font_window.grab_set()
        
        # Obtener fuentes disponibles
        available_fonts = sorted(font.families())
        
        # Frame para selección de fuente
        tk.Label(font_window, text="Familia de fuente:").pack(pady=5)
        font_listbox = tk.Listbox(font_window, height=8)
        font_listbox.pack(pady=5, padx=10, fill=tk.BOTH, expand=True)
        
        # Buscar y seleccionar la fuente actual
        for idx, f in enumerate(available_fonts):
            font_listbox.insert(tk.END, f)
            if f == self.font_family:
                font_listbox.selection_set(idx)
                font_listbox.see(idx)
        
        # Tamaño de fuente
        tk.Label(font_window, text="Tamaño:").pack(pady=5)
        size_var = tk.StringVar(value=str(self.font_size))
        size_spinbox = tk.Spinbox(
            font_window, from_=8, to=72, textvariable=size_var, width=10
        )
        size_spinbox.pack(pady=5)
        
        def aplicar_fuente():
            seleccion = font_listbox.curselection()
            if seleccion:
                nueva_fuente = font_listbox.get(seleccion[0])
                nuevo_tamaño = int(size_var.get())
                self.font_family = nueva_fuente
                self.font_size = nuevo_tamaño
                self.text_area.config(font=(self.font_family, self.font_size))
                self.update_line_numbers()
                font_window.destroy()
            else:
                messagebox.showwarning("Advertencia", "Por favor selecciona una fuente")
        
        # Botones
        button_frame = tk.Frame(font_window)
        button_frame.pack(pady=10)
        tk.Button(button_frame, text="Aplicar", command=aplicar_fuente).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Cancelar", command=font_window.destroy).pack(side=tk.LEFT, padx=5)
    
    def abrir_archivo(self):
        filepath = filedialog.askopenfilename(
            filetypes = [("Archivos de texto", "*.txt"), ("Todos los archivos", "*.*")]
        )
        if not filepath:
            return
        try:
            with open(filepath, "r", encoding="utf-8") as file:
                contenido = file.read()
            self.text_area.delete(1.0, tk.END)
            self.text_area.insert(tk.END, contenido)
            self.update_line_numbers()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo abrir el archivo:\n{e}")
        
    def guardar_archivo(self):
        filepath = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Archivos de texto", "*.txt"), ("Todos los archivos", "*.*")]
        )
        if not filepath:
            return
        try:
            contenido = self.text_area.get(1.0, tk.END)
            with open(filepath, "w", encoding="utf-8") as file:
                file.write(contenido)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar el archivo:\n{e}")


if __name__ == "__main__":
    app = EditorNotas()
    app.mainloop()