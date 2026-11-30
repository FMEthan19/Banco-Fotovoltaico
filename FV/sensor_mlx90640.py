import random
import numpy as np

############################################################
# DETECCIÓN AUTOMÁTICA DE HARDWARE
############################################################

hardware_disponible = False

try:
    import board
    import busio
    import adafruit_mlx90640

    i2c = busio.I2C(board.SCL, board.SDA, frequency=400000)
    mlx = adafruit_mlx90640.MLX90640(i2c)

    ########################################################
    # REFRESH RATE
    ########################################################
    # 2 Hz = 500 ms
    # Compatible con monitoreo térmico estable.
    ########################################################

    mlx.refresh_rate = adafruit_mlx90640.RefreshRate.REFRESH_2_HZ

    ########################################################
    # BUFFER GLOBAL
    ########################################################

    frame = [0] * 768

    hardware_disponible = True

except:
    hardware_disponible = False

############################################################
# VARIABLES SIMULACIÓN
############################################################

base_temp = 28.0
rising = True

############################################################
# LECTURA PRINCIPAL
############################################################

def leer_datos():

    if hardware_disponible:
        return leer_datos_reales()

    else:
        return leer_datos_simulados()

############################################################
# LECTURA REAL MLX90640
############################################################

def leer_datos_reales():

    try:
        ####################################################
        # LECTURA FRAME COMPLETO
        ####################################################

        mlx.getFrame(frame)

        matriz = np.reshape(frame, (24, 32))

        ####################################################
        # EXTRACCIÓN DE PARÁMETROS TÉRMICOS
        ####################################################

        temp_max = np.max(matriz)
        temp_min = np.min(matriz)
        temp_centro = matriz[12][16]

        return matriz, round(temp_max, 2), round(temp_min, 2), round(temp_centro, 2)

    except:
        return None, None, None, None

############################################################
# SIMULACIÓN WINDOWS
############################################################

def leer_datos_simulados():

    global base_temp, rising

    if rising:
        base_temp += 0.2

        if base_temp >= 45:
            rising = False

    else:
        base_temp -= 0.2

        if base_temp <= 28:
            rising = True

    ########################################################
    # MATRIZ TÉRMICA SIMULADA
    ########################################################

    matriz = np.random.normal(base_temp, 0.6, (24, 32))

    ########################################################
    # HOTSPOT SIMULADO
    ########################################################

    hotspot_x = random.randint(10, 20)
    hotspot_y = random.randint(8, 16)

    matriz[hotspot_y][hotspot_x] += random.uniform(3, 7)

    ########################################################
    # PARÁMETROS TÉRMICOS
    ########################################################

    temp_max = np.max(matriz)
    temp_min = np.min(matriz)
    temp_centro = matriz[12][16]

    return matriz, round(temp_max, 2), round(temp_min, 2), round(temp_centro, 2)
