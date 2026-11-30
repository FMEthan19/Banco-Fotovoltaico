import tkinter as tk
from PIL import Image, ImageTk
import matplotlib.pyplot as plt
import numpy as np
from datetime import datetime
import sensor_mlx90640

class TestMLX90640:

    def __init__(self, root):

        self.root = root
        self.root.title("Prueba MLX90640")
        self.root.geometry("500x650")

        self.running = False
        self.current_matrix = None

        ####################################################
        # LABEL IMAGEN
        ####################################################

        self.image_label = tk.Label(root)
        self.image_label.pack(pady=10)

        ####################################################
        # LABEL TEMPERATURAS
        ####################################################

        self.label_max = tk.Label(root, text="Temp Máx: -- °C")
        self.label_max.pack()

        self.label_min = tk.Label(root, text="Temp Min: -- °C")
        self.label_min.pack()

        self.label_center = tk.Label(root, text="Temp Centro: -- °C")
        self.label_center.pack()

        ####################################################
        # BOTONES
        ####################################################

        tk.Button(root, text="Iniciar", command=self.iniciar).pack(pady=5)
        tk.Button(root, text="Detener", command=self.detener).pack(pady=5)
        tk.Button(root, text="Guardar Imagen", command=self.guardar_imagen).pack(pady=5)

    ########################################################
    # INICIAR
    ########################################################

    def iniciar(self):
        self.running = True
        self.actualizar()

    ########################################################
    # DETENER
    ########################################################

    def detener(self):
        self.running = False

    ########################################################
    # ACTUALIZAR FRAME
    ########################################################

    def actualizar(self):

        if not self.running:
            return

        matriz, tmax, tmin, tcenter = sensor_mlx90640.leer_datos()

        if matriz is not None:

            self.current_matrix = matriz

            self.label_max.config(text=f"Temp Máx: {tmax:.2f} °C")
            self.label_min.config(text=f"Temp Min: {tmin:.2f} °C")
            self.label_center.config(text=f"Temp Centro: {tcenter:.2f} °C")

            self.mostrar_imagen(matriz)

        self.root.after(500, self.actualizar)

    ########################################################
    # MOSTRAR IMAGEN TÉRMICA
    ########################################################

    def mostrar_imagen(self, matriz):

        plt.figure(figsize=(4,3))
        plt.imshow(matriz)
        plt.axis('off')

        filename = "temp_preview.png"
        plt.savefig(filename, bbox_inches='tight', pad_inches=0)
        plt.close()

        img = Image.open(filename)
        img = img.resize((320, 240))

        imgtk = ImageTk.PhotoImage(img)

        self.image_label.imgtk = imgtk
        self.image_label.configure(image=imgtk)

    ########################################################
    # GUARDAR IMAGEN
    ########################################################

    def guardar_imagen(self):

        if self.current_matrix is None:
            return

        filename = datetime.now().strftime("termica_%Y%m%d_%H%M%S.png")

        plt.figure(figsize=(6,4))
        plt.imshow(self.current_matrix)
        plt.colorbar()
        plt.savefig(filename)
        plt.close()

        print(f"Imagen guardada: {filename}")

############################################################
# EJECUCIÓN
############################################################

root = tk.Tk()
app = TestMLX90640(root)
root.mainloop()
