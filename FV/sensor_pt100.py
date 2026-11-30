"""
============================================================
MÓDULO PT100 + ADS1115
------------------------------------------------------------
Sensor: PT100 (3 hilos convertido a 2 hilos)
ADC: ADS1115

Método:
- Divisor resistivo
- PT100 + resistencia fija de 100Ω
- Lectura por ADS1115

Modo híbrido:
- Raspberry Pi → lectura real
- Windows → simulación

============================================================
"""

import random
import time
import platform

############################################################
# DETECCIÓN DE ENTORNO
############################################################

if platform.system() == "Linux":
    hardware_disponible = True
else:
    hardware_disponible = False

############################################################
# CONSTANTES DEL CIRCUITO
############################################################

# Alimentación divisor resistivo
VCC = 3.3

# Resistencia fija precisión
R_FIJA = 100.0

# ADS1115
GAIN = 1

# Full scale según gain=1
FSR = 4.096

# Promedio de muestras
NUM_MUESTRAS = 50

############################################################
# INICIALIZACIÓN ADS1115
############################################################

if hardware_disponible:

    try:

        import Adafruit_ADS1x15

        adc = Adafruit_ADS1x15.ADS1115(
            address=0x48,
            busnum=1
        )

        print("ADS1115 PT100 inicializado correctamente")

    except Exception as e:

        hardware_disponible = False

        print("Error inicializando ADS1115:", e)

############################################################
# VARIABLES SIMULACIÓN
############################################################

simulated_temp = 25.0
rising = True

############################################################
# FUNCIÓN PRINCIPAL
############################################################

def leer_temperatura():

    if hardware_disponible:
        return leer_temperatura_real()

    else:
        return leer_temperatura_simulada()

############################################################
# LECTURA REAL
############################################################

def leer_temperatura_real():

    try:

        ####################################################
        # PROMEDIO DE MUESTRAS
        ####################################################

        suma_raw = 0

        for _ in range(NUM_MUESTRAS):

            raw = adc.read_adc(0, gain=GAIN)

            suma_raw += raw

            time.sleep(0.005)

        ####################################################
        # PROMEDIO FINAL
        ####################################################

        raw_promedio = suma_raw / NUM_MUESTRAS

        ####################################################
        # RAW → VOLTAJE
        ####################################################

        voltaje = (raw_promedio * FSR) / 32767

        ####################################################
        # VALIDACIÓN VOLTAJE
        ####################################################

        if voltaje <= 0:

            print("Voltaje inválido: <= 0V")

            return None

        if voltaje >= VCC:

            print("Voltaje inválido: >= VCC")

            return None

        ####################################################
        # CÁLCULO RESISTENCIA PT100
        ####################################################

        r_pt100 = (voltaje * R_FIJA) / (VCC - voltaje)

        ####################################################
        # CÁLCULO TEMPERATURA
        ####################################################

        temperatura = (r_pt100 - 100.0) / 0.385

        ####################################################
        # DIAGNÓSTICO
        ####################################################

        print(
            f"RAW={raw_promedio:.1f} | "
            f"Voltaje={voltaje:.4f}V | "
            f"R_PT100={r_pt100:.2f}Ω | "
            f"Temp={temperatura:.2f}°C"
        )

        ####################################################
        # VALIDACIÓN TEMPERATURA
        ####################################################

        if temperatura < -50 or temperatura > 200:

            print("Temperatura fuera de rango")

            return None

        ####################################################
        # RETORNO
        ####################################################

        return round(temperatura, 2)

    except Exception as e:

        print("Error lectura PT100:", e)

        return None

############################################################
# SIMULACIÓN WINDOWS
############################################################

def leer_temperatura_simulada():

    global simulated_temp
    global rising

    ########################################################
    # SUBIDA / BAJADA
    ########################################################

    if rising:

        simulated_temp += 0.3

        if simulated_temp >= 45:
            rising = False

    else:

        simulated_temp -= 0.3

        if simulated_temp <= 25:
            rising = True

    ########################################################
    # RUIDO
    ########################################################

    ruido = random.uniform(-0.15, 0.15)

    ########################################################
    # RETORNO
    ########################################################

    return round(simulated_temp + ruido, 2)

############################################################
# PRUEBA LOCAL
############################################################

if __name__ == "__main__":

    while True:

        temperatura = leer_temperatura()

        if temperatura is not None:

            print(f"Temperatura GUI: {temperatura:.2f} °C")

        else:

            print("Temperatura GUI: ERROR")

        time.sleep(1)
