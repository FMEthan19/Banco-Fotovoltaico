import tkinter as tk
import sensor_ina219

class TestINA219:

    def __init__(self, root):

        self.root = root
        self.root.title("Prueba INA219")
        self.root.geometry("300x180")

        self.running = False

        self.label_volt = tk.Label(root, text="Voltaje: -- V")
        self.label_volt.pack(pady=5)

        self.label_corr = tk.Label(root, text="Corriente: -- A")
        self.label_corr.pack(pady=5)

        self.label_power = tk.Label(root, text="Potencia: -- W")
        self.label_power.pack(pady=5)

        tk.Button(root, text="Iniciar Prueba", command=self.iniciar).pack(pady=5)
        tk.Button(root, text="Detener Prueba", command=self.detener).pack(pady=5)

    def iniciar(self):
        self.running = True
        self.actualizar()

    def detener(self):
        self.running = False

    def actualizar(self):

        if not self.running:
            return

        volt, corr_mA, _ = sensor_ina219.leer_datos()

        corr = corr_mA / 1000
        power = volt * corr

        self.label_volt.config(text=f"Voltaje: {volt:.2f} V")
        self.label_corr.config(text=f"Corriente: {corr:.3f} A")
        self.label_power.config(text=f"Potencia: {power:.3f} W")

        self.root.after(1000, self.actualizar)


root = tk.Tk()
app = TestINA219(root)
root.mainloop()
