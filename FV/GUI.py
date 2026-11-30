import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt
import csv
import numpy as np
import time

import control_iluminacion as luces
import sensor_ina219
import sensor_irradiancia
import sensor_pt100
import sensor_mlx90640


class BancoPruebasGUI:

    def __init__(self, root):

        self.root = root
        self.root.title("Banco de Pruebas Fotovoltaico")
        self.root.geometry("1024x600")

        self.test_running = False
        self.tipo_medicion = tk.StringVar(value="Panel con carga")

        self.estado_bombillos = [0] * 12
        self.botones_matriz = []

        self.hist_tiempo = []
        self.hist_volt = []
        self.hist_corr = []
        self.hist_power = []
        self.hist_irr = []
        self.hist_temp = []

        self.start_time = None

        # Inicializar MCP23017 antes de permitir el control desde la GUI.
        self.hardware_ok = False
        try:
            luces.inicializar()
            self.hardware_ok = True
        except Exception as exc:
            messagebox.showerror(
                "Error de inicializacion I2C",
                "No fue posible inicializar los MCP23017.\\n\\n"
                f"{exc}\\n\\n"
                "El control de iluminacion quedara bloqueado."
            )

        self.crear_interfaz()
        self.actualizar_graficas()

        self.root.protocol("WM_DELETE_WINDOW", self.cerrar_aplicacion)

    ########################################################
    # INTERFAZ
    ########################################################

    def crear_interfaz(self):

        frame_principal = tk.Frame(self.root)
        frame_principal.pack(fill="both", expand=True)

        frame_izquierdo = tk.Frame(frame_principal, width=220)
        frame_izquierdo.pack(side="left", fill="y", padx=5, pady=5)

        frame_iluminacion = tk.LabelFrame(frame_izquierdo, text="Control Iluminación")
        frame_iluminacion.pack(fill="x", pady=5)

        self.label_estado = tk.Label(frame_iluminacion, text="Estado: APAGADO")
        self.label_estado.pack()

        tk.Button(frame_iluminacion, text="ALTA",
                  command=lambda: self.set_halogen_state("ALTA")).pack(pady=2)

        tk.Button(frame_iluminacion, text="BAJA",
                  command=lambda: self.set_halogen_state("BAJA")).pack(pady=2)

        tk.Button(frame_iluminacion, text="MATRIZ",
                  command=self.abrir_matriz).pack(pady=2)

        tk.Button(frame_iluminacion, text="APAGAR",
                  command=lambda: self.set_halogen_state("APAGADO")).pack(pady=2)

        frame_sensores = tk.LabelFrame(frame_izquierdo, text="Estado Sensores")
        frame_sensores.pack(fill="x", pady=5)

        self.label_volt = tk.Label(frame_sensores, text="Voltaje: -- V")
        self.label_volt.pack()

        self.label_corr = tk.Label(frame_sensores, text="Corriente: -- A")
        self.label_corr.pack()

        self.label_power = tk.Label(frame_sensores, text="Potencia: -- W")
        self.label_power.pack()

        self.label_irr = tk.Label(frame_sensores, text="Irradiancia: -- W/m²")
        self.label_irr.pack()

        self.label_temp = tk.Label(frame_sensores, text="Temperatura: -- °C")
        self.label_temp.pack()

        # Selección del tipo de medición
        frame_tipo_medicion = tk.Frame(frame_sensores)
        frame_tipo_medicion.pack(fill="x", padx=5, pady=(8, 4))

        tk.Label(frame_tipo_medicion, text="Tipo de medición:").pack(anchor="w")
        self.selector_medicion = ttk.Combobox(
            frame_tipo_medicion,
            textvariable=self.tipo_medicion,
            values=("Isc", "Voc", "Panel con carga"),
            state="readonly"
        )
        self.selector_medicion.pack(fill="x", pady=(2, 0))
        self.selector_medicion.bind(
            "<<ComboboxSelected>>",
            self.cambiar_tipo_medicion
        )

        frame_derecho = tk.Frame(frame_principal)
        frame_derecho.pack(side="right", fill="both", expand=True)

        frame_iv = tk.LabelFrame(frame_derecho, text="Curva I-V")
        frame_iv.pack(fill="both", expand=True, padx=5, pady=5)

        self.fig_iv = plt.Figure(figsize=(6, 2.4))
        self.ax_iv = self.fig_iv.add_subplot(111)

        self.canvas_iv = FigureCanvasTkAgg(self.fig_iv, master=frame_iv)
        self.canvas_iv.get_tk_widget().pack(fill="both", expand=True)

        frame_pv = tk.LabelFrame(frame_derecho, text="Curva P-V")
        frame_pv.pack(fill="both", expand=True, padx=5, pady=5)

        self.fig_pv = plt.Figure(figsize=(6, 2.4))
        self.ax_pv = self.fig_pv.add_subplot(111)

        self.canvas_pv = FigureCanvasTkAgg(self.fig_pv, master=frame_pv)
        self.canvas_pv.get_tk_widget().pack(fill="both", expand=True)

        frame_botones = tk.Frame(frame_derecho)
        frame_botones.pack(pady=5)

        tk.Button(frame_botones, text="Iniciar Prueba",
                  command=self.iniciar_prueba).pack(side="left", padx=5)

        tk.Button(frame_botones, text="Detener Prueba",
                  command=self.detener_prueba).pack(side="left", padx=5)

        tk.Button(frame_botones, text="Guardar Datos",
                  command=self.guardar_datos).pack(side="left", padx=5)

        tk.Button(frame_izquierdo, text="Imagen Térmica",
                  command=self.ver_imagen_termica).pack(pady=10)

    ########################################################
    # ILUMINACIÓN
    ########################################################

    def set_halogen_state(self, estado):

        if not self.hardware_ok:
            messagebox.showwarning(
                "Control no disponible",
                "Los MCP23017 no se inicializaron correctamente."
            )
            return

        if estado == "ALTA":
            luces.encender_altas()
            self.estado_bombillos = [2] * 12

        elif estado == "BAJA":
            luces.encender_bajas()
            self.estado_bombillos = [1] * 12

        elif estado == "APAGADO":
            luces.apagar()
            self.estado_bombillos = [0] * 12

        self.label_estado.config(text=f"Estado: {estado}")

        if hasattr(self, "ventana_matriz"):
            if self.ventana_matriz.winfo_exists():
                self.actualizar_botones_matriz()

    ########################################################
    # MATRIZ
    ########################################################

    def abrir_matriz(self):

        if hasattr(self, "ventana_matriz"):
            if self.ventana_matriz.winfo_exists():
                self.ventana_matriz.lift()
                return

        self.ventana_matriz = tk.Toplevel(self.root)
        self.ventana_matriz.title("Control Matricial Halógenos")

        self.botones_matriz = []

        for i in range(12):

            btn = tk.Button(
                self.ventana_matriz,
                width=12,
                height=3,
                command=lambda idx=i: self.cambiar_estado_bombillo(idx)
            )

            btn.grid(row=i // 4, column=i % 4, padx=5, pady=5)

            self.botones_matriz.append(btn)

        self.actualizar_botones_matriz()

    def cambiar_estado_bombillo(self, idx):

        if not self.hardware_ok:
            messagebox.showwarning(
                "Control no disponible",
                "Los MCP23017 no se inicializaron correctamente."
            )
            return

        self.estado_bombillos[idx] = (self.estado_bombillos[idx] + 1) % 3
        luces.control_halogenos(idx, self.estado_bombillos[idx])
        self.actualizar_botones_matriz()

    def actualizar_botones_matriz(self):

        textos = {0: "APAGADO", 1: "BAJA", 2: "ALTA"}
        colores = {0: "lightgray", 1: "khaki", 2: "orange"}

        for i, btn in enumerate(self.botones_matriz):

            if btn.winfo_exists():

                estado = self.estado_bombillos[i]

                btn.config(
                    text=f"B{i+1}\n{textos[estado]}",
                    bg=colores[estado]
                )

    ########################################################
    # SENSORES
    ########################################################

    def cambiar_tipo_medicion(self, event=None):
        """
        Cambia la presentación de las gráficas según el tipo de medición.
        Se limpian los datos anteriores para evitar mezclar mediciones distintas.
        """
        if self.test_running:
            self.detener_prueba()

        self.hist_tiempo.clear()
        self.hist_volt.clear()
        self.hist_corr.clear()
        self.hist_power.clear()
        self.hist_irr.clear()
        self.hist_temp.clear()

        self.actualizar_graficas()

    def actualizar_graficas(self):
        modo = self.tipo_medicion.get()

        self.ax_iv.clear()
        self.ax_pv.clear()

        if modo == "Isc":
            self.ax_iv.set_title("Corriente de cortocircuito (Isc) vs Tiempo")
            self.ax_iv.set_xlabel("Tiempo (s)")
            self.ax_iv.set_ylabel("Corriente (A)")
            self.ax_iv.grid(True)

            self.ax_pv.set_title("Temperatura vs Tiempo")
            self.ax_pv.set_xlabel("Tiempo (s)")
            self.ax_pv.set_ylabel("Temperatura (°C)")
            self.ax_pv.grid(True)

        elif modo == "Voc":
            self.ax_iv.set_title("Voltaje de circuito abierto (Voc) vs Tiempo")
            self.ax_iv.set_xlabel("Tiempo (s)")
            self.ax_iv.set_ylabel("Voltaje (V)")
            self.ax_iv.grid(True)

            self.ax_pv.set_title("Temperatura vs Tiempo")
            self.ax_pv.set_xlabel("Tiempo (s)")
            self.ax_pv.set_ylabel("Temperatura (°C)")
            self.ax_pv.grid(True)

        else:
            self.ax_iv.set_title("Curva I-V")
            self.ax_iv.set_xlabel("Voltaje (V)")
            self.ax_iv.set_ylabel("Corriente (A)")
            self.ax_iv.grid(True)

            self.ax_pv.set_title("Curva P-V")
            self.ax_pv.set_xlabel("Voltaje (V)")
            self.ax_pv.set_ylabel("Potencia (W)")
            self.ax_pv.grid(True)

        self.fig_iv.tight_layout()
        self.fig_pv.tight_layout()
        self.canvas_iv.draw()
        self.canvas_pv.draw()

    def iniciar_prueba(self):

        if self.test_running:
            return

        # Cada ejecución inicia una adquisición nueva.
        self.hist_tiempo.clear()
        self.hist_volt.clear()
        self.hist_corr.clear()
        self.hist_power.clear()
        self.hist_irr.clear()
        self.hist_temp.clear()

        self.start_time = time.time()
        self.test_running = True
        self.actualizar_graficas()
        self.actualizar_sensores()

    def actualizar_sensores(self):

        if not self.test_running:
            return

        volt, corr, power = sensor_ina219.leer_datos()
        _, irr = sensor_irradiancia.leer_irradiancia()
        temp = sensor_pt100.leer_temperatura()

        tiempo_actual = round(time.time() - self.start_time, 2)

        self.label_volt.config(text=f"Voltaje: {volt:.2f} V")
        self.label_corr.config(text=f"Corriente: {corr/1000:.3f} A")
        self.label_power.config(text=f"Potencia: {power:.2f} W")
        self.label_irr.config(text=f"Irradiancia: {irr:.2f} W/m²")
        self.label_temp.config(text=f"Temperatura: {temp:.2f} °C")

        self.hist_tiempo.append(tiempo_actual)
        self.hist_volt.append(volt)
        self.hist_corr.append(corr/1000)
        self.hist_power.append(power)
        self.hist_irr.append(irr)
        self.hist_temp.append(temp)

        modo = self.tipo_medicion.get()

        self.ax_iv.clear()
        self.ax_pv.clear()

        if modo == "Isc":
            self.ax_iv.plot(
                self.hist_tiempo, self.hist_corr,
                marker="o", markersize=3, label="Isc"
            )
            self.ax_iv.set_title("Corriente de cortocircuito (Isc) vs Tiempo")
            self.ax_iv.set_xlabel("Tiempo (s)")
            self.ax_iv.set_ylabel("Corriente (A)")
            self.ax_iv.grid(True)

            self.ax_pv.plot(
                self.hist_tiempo, self.hist_temp,
                marker="o", markersize=3, label="Temperatura"
            )
            self.ax_pv.set_title("Temperatura vs Tiempo")
            self.ax_pv.set_xlabel("Tiempo (s)")
            self.ax_pv.set_ylabel("Temperatura (°C)")
            self.ax_pv.grid(True)

        elif modo == "Voc":
            self.ax_iv.plot(
                self.hist_tiempo, self.hist_volt,
                marker="o", markersize=3, label="Voc"
            )
            self.ax_iv.set_title("Voltaje de circuito abierto (Voc) vs Tiempo")
            self.ax_iv.set_xlabel("Tiempo (s)")
            self.ax_iv.set_ylabel("Voltaje (V)")
            self.ax_iv.grid(True)

            self.ax_pv.plot(
                self.hist_tiempo, self.hist_temp,
                marker="o", markersize=3, label="Temperatura"
            )
            self.ax_pv.set_title("Temperatura vs Tiempo")
            self.ax_pv.set_xlabel("Tiempo (s)")
            self.ax_pv.set_ylabel("Temperatura (°C)")
            self.ax_pv.grid(True)

        else:
            # En modo con carga, cada muestra aporta un punto (V, I).
            # Para obtener una curva completa, el punto de operación debe
            # cambiarse durante la prueba mediante la carga externa.
            self.ax_iv.plot(
                self.hist_volt, self.hist_corr,
                marker="o", markersize=3, linestyle="-"
            )
            self.ax_iv.set_title("Curva I-V")
            self.ax_iv.set_xlabel("Voltaje (V)")
            self.ax_iv.set_ylabel("Corriente (A)")
            self.ax_iv.grid(True)

            self.ax_pv.plot(
                self.hist_volt, self.hist_power,
                marker="o", markersize=3, linestyle="-"
            )
            self.ax_pv.set_title("Curva P-V")
            self.ax_pv.set_xlabel("Voltaje (V)")
            self.ax_pv.set_ylabel("Potencia (W)")
            self.ax_pv.grid(True)

        self.fig_iv.tight_layout()
        self.fig_pv.tight_layout()
        self.canvas_iv.draw()
        self.canvas_pv.draw()

        self.root.after(1000, self.actualizar_sensores)

    def detener_prueba(self):
        self.test_running = False
        self.tipo_medicion = tk.StringVar(value="Panel con carga")

    ########################################################
    # CSV
    ########################################################

    def guardar_datos(self):

        archivo = filedialog.asksaveasfilename(defaultextension=".csv")

        if archivo:

            with open(archivo, mode="w", newline="") as file:

                writer = csv.writer(file)

                writer.writerow([
                    "Tipo_medicion",
                    "Tiempo_s",
                    "Voltaje",
                    "Corriente",
                    "Potencia",
                    "Irradiancia",
                    "Temperatura"
                ])

                for i in range(len(self.hist_volt)):

                    writer.writerow([
                        self.tipo_medicion.get(),
                        self.hist_tiempo[i],
                        self.hist_volt[i],
                        self.hist_corr[i],
                        self.hist_power[i],
                        self.hist_irr[i],
                        self.hist_temp[i]
                    ])

    ########################################################
    # TÉRMICA
    ########################################################

    def ver_imagen_termica(self):

        matriz, _, _, _ = sensor_mlx90640.leer_datos()

        if matriz is None:
            return

        ventana = tk.Toplevel(self.root)
        ventana.title("Imagen Térmica")

        fig = plt.Figure(figsize=(5, 4))
        ax = fig.add_subplot(111)

        ax.imshow(matriz)

        canvas = FigureCanvasTkAgg(fig, master=ventana)
        canvas.get_tk_widget().pack(fill="both", expand=True)
        canvas.draw()

    ########################################################
    # CIERRE
    ########################################################

    def cerrar_aplicacion(self):

        try:
            if self.hardware_ok:
                luces.apagar()
        except Exception as exc:
            messagebox.showerror("Error al apagar", str(exc))
        finally:
            try:
                luces.limpiar_gpio()
            except Exception as exc:
                messagebox.showerror("Error al cerrar I2C", str(exc))
            self.root.destroy()


if __name__ == "__main__":

    root = tk.Tk()
    app = BancoPruebasGUI(root)
    root.mainloop()


