import tkinter as tk
import sensor_pt100

class TestPT100:

    def __init__(self, root):

        self.root = root
        self.root.title("Prueba PT100")
        self.root.geometry("300x150")

        self.running = False

        self.label_temp = tk.Label(root, text="Temperatura: -- °C")
        self.label_temp.pack(pady=10)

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

        temperatura = sensor_pt100.leer_temperatura()

        self.label_temp.config(text=f"Temperatura: {temperatura:.2f} °C")

        self.root.after(1000, self.actualizar)


root = tk.Tk()
app = TestPT100(root)
root.mainloop()
