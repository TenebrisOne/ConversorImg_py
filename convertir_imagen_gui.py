"""
Conversor de Imágenes – DarkFrame Technologies Ultracompacto
Arrastre funcional garantizado
Lista de archivos HIPERCOMPACTA y reducida
Paleta rojiza sofisticada
Selección de tamaños ICO simplificada (Combobox)
"""
import re
from pathlib import Path
from tkinter import filedialog, messagebox, END
from PIL import Image
import customtkinter as ctk
from tkinterdnd2 import TkinterDnD, DND_FILES

# Configuración estética
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")
ACCENT = "#e63946"
ACCENT_HOVER = "#c1121f"
BG_MAIN = "#0b0b0f"
BG_SURFACE = "#1a1a24"
TEXT_PRIMARY = "#f1f5f9"

def convertir_archivo(ruta_entrada: str, formato_salida: str, carpeta_salida: Path, tamanos_ico=None):
    entrada = Path(ruta_entrada)
    if not entrada.is_file():
        return False, f"Archivo no encontrado: {entrada}"

    formato = formato_salida.lower().strip().lstrip(".")
    salida = carpeta_salida / f"{entrada.stem}.{formato}"

    try:
        with Image.open(entrada) as img:
            if formato in ("jpg", "jpeg") and img.mode in ("RGBA", "LA", "P"):
                img = img.convert("RGB")
            if formato == "ico":
                if not tamanos_ico:
                    tamanos_ico = [(16,16),(32,32),(48,48),(64,64),(128,128),(256,256)]
                img.save(salida, format="ICO", sizes=tamanos_ico)
            else:
                img.save(salida, format=formato_salida.upper())
            return True, f"✅ {entrada.name} → {salida.name}"
    except Exception as e:
        return False, f"❌ Error con {entrada.name}: {e}"

class CompactConverterApp(TkinterDnD.Tk):
    def __init__(self):
        super().__init__()
        self.title("🖤 Conversor Darkframe Technologies")
        self.geometry("650x460") # Ventana optimizada para pantallas normales
        self.minsize(600, 400)
        self.configure(bg=BG_MAIN)

        self.archivos = []
        self.widgets_archivo = []
        self.frame_ico = None
        self.tamanos_disponibles = [(16,16),(32,32),(48,48),(64,64),(128, 128),(256,256)]

        self._crear_widgets()
        self._configurar_drag_and_drop()

    def _crear_widgets(self):
        main = ctk.CTkFrame(self, corner_radius=0, fg_color=BG_MAIN)
        main.pack(fill="both", expand=True, padx=12, pady=8)

        # Título pequeño
        ctk.CTkLabel(main, text="🖤 Conversor de Imágenes DarkFrame Technologies",
                     font=("Segoe UI", 16, "bold"),
                     text_color=ACCENT).pack(pady=(0, 6))

        # Zona de arrastre
        self.zona_drop = ctk.CTkFrame(main, corner_radius=6,
                                       fg_color=BG_SURFACE,
                                      border_width=1, border_color=ACCENT)
        self.zona_drop.pack(fill="x", ipady=6, pady=(0, 4))
        self.label_drop = ctk.CTkLabel(self.zona_drop,
                                       text="⬇️ Arrastra imágenes aquí (o haz clic)",
                                       font=("Segoe UI", 10, "italic"),
                                       text_color=TEXT_PRIMARY)
        self.label_drop.pack(expand=True)
        self.label_drop.bind("<Button-1>", lambda e: self.agregar_archivos())
        self.zona_drop.bind("<Button-1>", lambda e: self.agregar_archivos())

        # === SECCIÓN DE ARCHIVOS REDUCIDA ===
        ctk.CTkLabel(main, text="📋 Archivos",
                     font=("Segoe UI", 9, "bold"),
                     text_color=TEXT_PRIMARY).pack(anchor="w", pady=(2, 1))

        # Marco contenedor (solo para el borde visual)
        self.lista_borde = ctk.CTkFrame(main,
                                        border_width=1,
                                        border_color=ACCENT,
                                        corner_radius=4,
                                        fg_color="transparent")
        self.lista_borde.pack(fill="x", pady=(0, 6)) # Margen inferior para separar botones

        # Contenedor scrollable FORZADO A SER PEQUEÑO (Height fijo)
        # height=40: Una franja delgada. Si hay muchos archivos, aparece scroll dentro de esta franja.
        self.lista_container = ctk.CTkScrollableFrame(self.lista_borde,
                                                       fg_color=BG_SURFACE,
                                                       height=40,
                                                       corner_radius=2,
                                                       scrollbar_button_color="#444444")
        self.lista_container.pack(fill="x", padx=1, pady=1) # Margen interno para que no toque el borde

        # Botones Agregar / Limpiar
        frame_btn = ctk.CTkFrame(main, fg_color="transparent")
        frame_btn.pack(fill="x", pady=(0, 4))

        self.btn_agregar = ctk.CTkButton(frame_btn, text=" Agregar",
                                         command=self.agregar_archivos,
                                         fg_color=ACCENT, hover_color=ACCENT_HOVER,
                                          font=("Segoe UI", 10), height=22)
        self.btn_agregar.pack(side="left", padx=(0, 4))

        self.btn_limpiar = ctk.CTkButton(frame_btn, text="🗑️ Limpiar",
                                         command=self.limpiar_lista,
                                         fg_color="transparent", border_width=1,
                                         border_color=ACCENT,
                                         text_color=ACCENT,
                                         hover_color=ACCENT,
                                         font=("Segoe UI", 10), height=22)
        self.btn_limpiar.pack(side="left")

        # Opciones de conversión
        opciones = ctk.CTkFrame(main, corner_radius=6, fg_color=BG_SURFACE)
        opciones.pack(fill="x", ipady=2, pady=(0, 4))

        # Formato
        frm_for = ctk.CTkFrame(opciones, fg_color="transparent")
        frm_for.pack(side="left", padx=(8, 6), pady=4)
        ctk.CTkLabel(frm_for, text="🎯 Formato",
                     font=("Segoe UI", 9, "bold")).pack(anchor="w")
        self.formato = ctk.CTkComboBox(frm_for,
                                       values=["png", "jpg", "jpeg", "webp", "ico", "bmp", "tiff"],
                                       font=("Segoe UI", 10),
                                       dropdown_font=("Segoe UI", 9),
                                       state="readonly",
                                       width=70,
                                       command=self._toggle_ico)
        self.formato.set("webp")
        self.formato.pack(pady=(1, 0))

        # Tamaño ICO
        frm_tam = ctk.CTkFrame(opciones, fg_color="transparent")
        self.frame_ico = frm_tam
        ctk.CTkLabel(frm_tam, text="🖌️ Tamaño",
                     font=("Segoe UI", 9, "bold")).pack(anchor="w")
        self.tam_ico_var = ctk.CTkComboBox(frm_tam,
                                           values=["Todos los tamaños"] +
                                                  [f"{w}×{h}" for w, h in self.tamanos_disponibles],
                                           font=("Segoe UI", 10),
                                           dropdown_font=("Segoe UI", 9),
                                           state="readonly",
                                           width=118)
        self.tam_ico_var.set("Todos los tamaños")
        self.tam_ico_var.pack(pady=(1, 0))
        frm_tam.pack_forget()

        # Carpeta
        frm_carp = ctk.CTkFrame(opciones, fg_color="transparent")
        frm_carp.pack(side="left", fill="x", expand=True, padx=(0, 8), pady=4)
        ctk.CTkLabel(frm_carp, text="📁 Carpeta de salida",
                     font=("Segoe UI", 9, "bold")).pack(anchor="w")
        inner = ctk.CTkFrame(frm_carp, fg_color="transparent")
        inner.pack(fill="x", pady=(1, 0))
        self.entry_carp = ctk.CTkEntry(inner, font=("Segoe UI", 10),
                                       placeholder_text="output", height=24)
        self.entry_carp.insert(0, "output")
        self.entry_carp.pack(side="left", fill="x", expand=True)
        ctk.CTkButton(inner, text="", width=26, height=24,
                      command=self.elegir_carpeta,
                      fg_color=ACCENT, hover_color=ACCENT_HOVER,
                      font=("Segoe UI", 10)).pack(side="left", padx=(3, 0))

        # Botón Convertir
        self.btn_conv = ctk.CTkButton(main, text="🔥 Convertir ahora",
                                      command=self.iniciar_conversion,
                                      height=26,
                                      fg_color=ACCENT, hover_color=ACCENT_HOVER,
                                      font=("Segoe UI", 11, "bold"))
        self.btn_conv.pack(pady=(0, 2))

        # Barra de progreso
        self.progress = ctk.CTkProgressBar(main, mode="indeterminate", height=4,
                                           corner_radius=2, progress_color=ACCENT)

        # Registro
        ctk.CTkLabel(main, text="📝 Registro",
                     font=("Segoe UI", 9, "bold"),
                     text_color=TEXT_PRIMARY).pack(anchor="w", pady=(2, 1))
        self.log = ctk.CTkTextbox(main, height=50,
                                  font=("Consolas", 9),
                                  fg_color="#0f0f15",
                                  text_color="#e2e8f0",
                                  corner_radius=4)
        self.log.pack(fill="both", expand=True)
        self.log._textbox.tag_config("ok", foreground="#4ade80")
        self.log._textbox.tag_config("err", foreground="#f87171")

    def _configurar_drag_and_drop(self):
        for widget in (self.zona_drop, self.label_drop):
            widget.drop_target_register(DND_FILES)
            widget.dnd_bind("<<Drop>>", self.on_drop)

    def on_drop(self, event):
        data = event.data
        paths = re.findall(r'\{([^}]*)\}', data)
        if not paths:
            lines = data.splitlines()
            paths = [l.strip() for l in lines if l.strip()]
            if not paths:
                paths = data.split()
        for p in paths:
            p = p.strip()
            if Path(p).suffix.lower() in (".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tiff", ".ico"):
                if p not in self.archivos:
                    self.archivos.append(p)
                    self._add_item(p)

    def _add_item(self, ruta):
        fila = ctk.CTkFrame(self.lista_container, fg_color="transparent")
        fila.pack(fill="x", pady=0)
        nombre = Path(ruta).name
        ctk.CTkLabel(fila, text=f"📄 {nombre}",
                     font=("Segoe UI", 8), anchor="w").pack(side="left", fill="x", expand=True)
        btn = ctk.CTkButton(fila, text="✕", width=14, height=14,
                            fg_color="transparent",
                            hover_color="#f87171",
                            font=("Segoe UI", 7),
                            command=lambda r=ruta, f=fila: self._del_item(r, f))
        btn.pack(side="right", padx=(1, 0))
        self.widgets_archivo.append(fila)

    def _del_item(self, ruta, fila):
        if ruta in self.archivos:
            self.archivos.remove(ruta)
        fila.destroy()
        self.widgets_archivo.remove(fila)

    def agregar_archivos(self):
        nuevos = filedialog.askopenfilenames(
            title="Seleccionar imágenes",
            filetypes=[("Imágenes", "*.png *.jpg *.jpeg *.webp *.bmp *.tiff *.ico"), ("Todos", "*.*")]
        )
        for a in nuevos:
            if a not in self.archivos:
                self.archivos.append(a)
                self._add_item(a)

    def limpiar_lista(self):
        self.archivos.clear()
        for w in self.widgets_archivo:
            w.destroy()
        self.widgets_archivo.clear()

    def elegir_carpeta(self):
        d = filedialog.askdirectory(title="Seleccionar carpeta")
        if d:
            self.entry_carp.delete(0, END)
            self.entry_carp.insert(0, d)

    def _toggle_ico(self, seleccion):
        if seleccion == "ico":
            self.frame_ico.pack(side="left", padx=(6, 0), pady=4,
                                after=self.formato.master, before=self.formato.master.master.winfo_children()[-1])
        else:
            self.frame_ico.pack_forget()

    def iniciar_conversion(self):
        if not self.archivos:
            messagebox.showwarning("Aviso", "No hay archivos seleccionados.")
            return
        formato = self.formato.get()
        carp = self.entry_carp.get().strip()
        if not carp:
            messagebox.showwarning("Aviso", "Indica carpeta de salida.")
            return
        output = Path(carp)
        try:
            output.mkdir(parents=True, exist_ok=True)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo crear la carpeta:\n{e}")
            return

        tamanos = None
        if formato == "ico":
            seleccion = self.tam_ico_var.get()
            if seleccion == "Todos los tamaños":
                tamanos = self.tamanos_disponibles
            else:
                partes = seleccion.split("×")
                if len(partes) == 2:
                    try:
                        w, h = int(partes[0]), int(partes[1])
                        tamanos = [(w, h)]
                    except:
                         messagebox.showwarning("Error", "Tamaño ICO no válido.")
                         return

        self.log.delete("1.0", END)
        self.log.insert(END, f"🔥 Iniciando conversión de {len(self.archivos)} archivos...\n")
        self.btn_conv.configure(state="disabled")
        self.progress.pack(pady=(0, 2))
        self.progress.start()
        self.update_idletasks()

        ok = 0
        ng = 0
        for arch in self.archivos:
            exito, msg = convertir_archivo(arch, formato, output, tamanos)
            tag = "ok" if exito else "err"
            self.log.insert(END, msg + "\n", tag)
            if exito: ok += 1
            else: ng += 1
            self.log.see(END)
            self.update_idletasks()

        self.progress.stop()
        self.progress.pack_forget()
        self.btn_conv.configure(state="normal")
        resumen = f"\n✨ Listo: {ok} éxitos, {ng} errores.\n"
        self.log.insert(END, resumen)
        messagebox.showinfo("Conversión terminada", resumen.strip())

if __name__ == "__main__":
    app = CompactConverterApp()
    app.mainloop()
