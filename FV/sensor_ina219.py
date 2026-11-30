"""
Modulo de prueba para sensor INA219
Compatible con:
- Raspberry Pi (lectura real por I2C)
- Windows / desarrollo (modo simulacion)

Este modulo permite probar la lectura de:
- Voltaje del bus
- Corriente
- Potencia
"""

# ==========================================================
# IMPORTAR LIBRERIAS
# ==========================================================

import random
import time


# ==========================================================
# DETECTAR SI SE ESTA EJECUTANDO EN RASPBERRY PI
# ==========================================================

try:
    import board
    import busio
    from adafruit_ina219 import INA219

    HARDWARE = True
    print("Modo Raspberry Pi: sensor INA219 activo")

except ModuleNotFoundError:

    HARDWARE = False
    print("Modo simulacion: sensor INA219 virtual")


# ==========================================================
# INICIALIZAR SENSOR SOLO SI HAY HARDWARE REAL
# ==========================================================

if HARDWARE:

    i2c = busio.I2C(board.SCL, board.SDA)

    ina219 = INA219(i2c)

    ########################################################
    # CONFIGURACION ADC
    ########################################################

    ina219.bus_adc_resolution = 12
    ina219.shunt_adc_resolution = 12


# ==========================================================
# FUNCION PARA LEER EL SENSOR
# ==========================================================

def leer_datos():
    """
    Devuelve las mediciones del sensor INA219.

    Retorna:
    voltaje (V)
    corriente (mA)
    potencia (mW)
    """

    if HARDWARE:

        ####################################################
        # SUBMUESTREO INTERNO
        ####################################################
        # Se toman 5 muestras rapidas y se promedian.
        ####################################################

        muestras_voltaje = []
        muestras_corriente = []
        muestras_potencia = []

        for _ in range(5):

            muestras_voltaje.append(ina219.bus_voltage)
            muestras_corriente.append(ina219.current)
            muestras_potencia.append(ina219.power)

            time.sleep(0.01)   # 10 ms

        voltaje = sum(muestras_voltaje) / len(muestras_voltaje)
        corriente = sum(muestras_corriente) / len(muestras_corriente)
        potencia = sum(muestras_potencia) / len(muestras_potencia)

    else:

        ####################################################
        # MODO SIMULACION
        ####################################################

        voltaje = round(random.uniform(10, 20), 2)
        corriente = round(random.uniform(0, 2000), 2)
        potencia = round((voltaje * corriente) / 1000, 2)

    return voltaje, corriente, potencia
