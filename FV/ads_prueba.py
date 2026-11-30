import tkinter as tk
import sensor_irradiancia

class TestIrradiancia:

    def __init__(self, root):

        self.root = root
        self.root.title("Prueba Irradiancia")
        self.root.geometry("300x150")

        self.running = False

        self.label_irr = tk.Label(root, text="Irradiancia: -- W/m²")
        self.label_irr.pack(pady=10)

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

        _, irradiancia = sensor_irradiancia.leer_irradiancia()

        self.label_irr.config(text=f"Irradiancia: {irradiancia:.1f} W/m²")

        self.root.after(1000, self.actualizar)


root = tk.Tk()
app = TestIrradiancia(root)
root.mainloop()
