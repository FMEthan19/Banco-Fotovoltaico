"""
PRUEBA DE LOS 12 BOMBILLOS HALÓGENOS
------------------------------------
Interfaz para probar individualmente cada bombillo H1-H12:
- BAJA: filamento rojo.
- ALTA: filamento negro.
- APAGAR: desactiva ambos filamentos.

También incluye controles globales para encender todos en BAJA,
todos en ALTA o apagar todos.

IMPORTANTE:
Este programa requiere la versión actualizada de
control_iluminacion.py, compatible con los MCP23017 0x27 y 0x21.
"""

import tkinter as tk
from tkinter import messagebox
import control_iluminacion as luces


class TestIluminacion:
    def __init__(self, root):
        self.root = root
        self.root.title("Banco fotovoltaico - Prueba de halógenos")
        self.root.geometry("900x650")
        self.root.minsize(760, 560)

        self.cerrando = False
        self.estados = [0] * 12
        self.etiquetas_estado = []

        self._crear_interfaz()
        self.root.protocol("WM_DELETE_WINDOW", self.cerrar)

        # Inicializar los MCP23017 y dejar todos los canales apagados.
        try:
            if hasattr(luces, "inicializar"):
                luces.inicializar()
            self.estados = luces.obtener_estado()
            self._actualizar_interfaz()
            self.label_general.config(text="Control inicializado. Todos apagados.")
        except Exception as exc:
            self.label_general.config(text="Error al inicializar el controlador.")
            messagebox.showerror(
                "Error de inicialización",
                "No fue posible inicializar el control de iluminación.\n\n"
                f"Detalle: {exc}\n\n"
                "Revise la conexión I2C, la alimentación y el módulo de control."
            )

    def _crear_interfaz(self):
        encabezado = tk.Label(
            self.root,
            text="PRUEBA INDIVIDUAL DE 12 HALÓGENOS",
            font=("Arial", 18, "bold")
        )
        encabezado.pack(pady=(12, 4))

        tk.Label(
            self.root,
            text="BAJA = cable rojo   |   ALTA = cable negro",
            font=("Arial", 11)
        ).pack(pady=(0, 10))

        # Controles generales
        marco_global = tk.LabelFrame(
            self.root, text="Control general", font=("Arial", 11, "bold"),
            padx=10, pady=8
        )
        marco_global.pack(fill="x", padx=15, pady=5)

        tk.Button(
            marco_global, text="TODOS EN BAJA", width=18, height=2,
            command=self.encender_todos_baja
        ).pack(side="left", padx=8)

        tk.Button(
            marco_global, text="TODOS EN ALTA", width=18, height=2,
            command=self.encender_todos_alta
        ).pack(side="left", padx=8)

        tk.Button(
            marco_global, text="APAGAR TODOS", width=18, height=2,
            command=self.apagar_todos
        ).pack(side="left", padx=8)

        # Matriz de 12 bombillos: 3 columnas x 4 filas.
        marco_bombillos = tk.LabelFrame(
            self.root, text="Control individual", font=("Arial", 11, "bold"),
            padx=10, pady=10
        )
        marco_bombillos.pack(fill="both", expand=True, padx=15, pady=8)

        for columna in range(3):
            marco_bombillos.grid_columnconfigure(columna, weight=1)

        for indice in range(12):
            fila = indice // 3
            columna = indice % 3

            tarjeta = tk.LabelFrame(
                marco_bombillos,
                text=f"HALÓGENO H{indice + 1}",
                font=("Arial", 10, "bold"),
                padx=7,
                pady=7
            )
            tarjeta.grid(
                row=fila, column=columna, padx=7, pady=7,
                sticky="nsew"
            )

            etiqueta = tk.Label(
                tarjeta,
                text="Estado: APAGADO",
                font=("Arial", 10),
                width=18
            )
            etiqueta.pack(pady=(0, 5))
            self.etiquetas_estado.append(etiqueta)

            botones = tk.Frame(tarjeta)
            botones.pack()

            tk.Button(
                botones, text="BAJA", width=7,
                command=lambda i=indice: self.cambiar_estado(i, 1)
            ).pack(side="left", padx=2)

            tk.Button(
                botones, text="ALTA", width=7,
                command=lambda i=indice: self.cambiar_estado(i, 2)
            ).pack(side="left", padx=2)

            tk.Button(
                botones, text="OFF", width=5,
                command=lambda i=indice: self.cambiar_estado(i, 0)
            ).pack(side="left", padx=2)

        self.label_general = tk.Label(
            self.root,
            text="Estado: APAGADO",
            font=("Arial", 11, "bold"),
            anchor="w"
        )
        self.label_general.pack(fill="x", padx=20, pady=(3, 10))

    def _ejecutar(self, funcion, mensaje_exito):
        try:
            funcion()
            self.estados = luces.obtener_estado()
            self._actualizar_interfaz()
            self.label_general.config(text=mensaje_exito)
        except Exception as exc:
            self.label_general.config(text="Error al ejecutar la orden.")
            messagebox.showerror(
                "Error de control",
                f"No se pudo ejecutar la orden.\n\nDetalle: {exc}"
            )

    def cambiar_estado(self, indice, estado):
        nombres = {0: "APAGADO", 1: "BAJA", 2: "ALTA"}
        self._ejecutar(
            lambda: luces.control_halogenos(indice, estado),
            f"H{indice + 1}: {nombres[estado]}"
        )

    def encender_todos_baja(self):
        if not messagebox.askyesno(
            "Confirmar encendido",
            "¿Desea encender los 12 bombillos en BAJA?"
        ):
            return
        self._ejecutar(luces.encender_bajas, "Los 12 bombillos están en BAJA.")

    def encender_todos_alta(self):
        if not messagebox.askyesno(
            "Confirmar encendido",
            "¿Desea encender los 12 bombillos en ALTA?"
        ):
            return
        self._ejecutar(luces.encender_altas, "Los 12 bombillos están en ALTA.")

    def apagar_todos(self):
        self._ejecutar(luces.apagar, "Todos los bombillos están APAGADOS.")

    def _actualizar_interfaz(self):
        nombres = {0: "APAGADO", 1: "BAJA", 2: "ALTA"}

        for indice, estado in enumerate(self.estados):
            self.etiquetas_estado[indice].config(
                text=f"Estado: {nombres[estado]}"
            )

        activos = sum(estado != 0 for estado in self.estados)
        if activos == 0:
            resumen = "Todos apagados"
        elif activos == 12 and all(estado == 1 for estado in self.estados):
            resumen = "Todos en BAJA"
        elif activos == 12 and all(estado == 2 for estado in self.estados):
            resumen = "Todos en ALTA"
        else:
            resumen = f"{activos} de 12 bombillos encendidos"

        # No sobrescribir mensajes de error con el resumen.
        self.label_general.config(text=f"Estado general: {resumen}")

    def cerrar(self):
        if self.cerrando:
            return
        self.cerrando = True

        try:
            luces.apagar()
        except Exception as exc:
            messagebox.showwarning(
                "Aviso",
                f"No fue posible confirmar el apagado de los halógenos:\n{exc}"
            )
        finally:
            try:
                luces.limpiar_gpio()
            except Exception as exc:
                messagebox.showwarning(
                    "Aviso",
                    f"Problema al cerrar el controlador:\n{exc}"
                )
            self.root.destroy()


if __name__ == "__main__":
    ventana = tk.Tk()
    aplicacion = TestIluminacion(ventana)
    ventana.mainloop()

