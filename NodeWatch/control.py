### Codi per gestionar els sensors i les dades que aquests generen i comprovar que funcionen correctament.

import sql
import statistics
from datetime import datetime
import missatge
import fitxers

lectures_calibracio = 30
finestra_analisi = 50
lectures_bloqueig = 20

# Aquesta funció serveix per registrar i enviar el mail per les alertes.
def registrar_i_notificar_anomalia(sensor, tipus_error, descripcio, valor=None):
    sql.guardar_alerta(sensor["id"], tipus_error, descripcio, valor)
    missatge.enviar_alerta_sensor(sensor, tipus_error, descripcio, valor)

# Aquesta funció serveis per fer la comprovació de que el sensor no doni dades fora de rang, que siguin similars.
# Si pasa aquestes proves indicar que esta ACTIU i guardar les dades i si es el contrari DEFECTUOS i enviar avis.
def validar_calibracio_inicial(sensor, lectures_row):

    valor = [row["valor"] for now in lectures_row]
    v_min = sensor["valor_min"]
    v_max = sensor["valor_max"]

    fora_de_rang = any(v < v_min or v > v_max for v in valor)
    totes_iguals = len(set(valor)) == 1

    mitjana = statistics.mean(valor)
    desviacio = statistics.stdev(valor) if len(valor) > 1 else 0.0

    if fora_de_rang or totes_iguals:
        motiu = "lectures fora del rang configurat" if fora_de_rang else "totes les 30 lectures són idèntiques (sensor bloquejat)"
        sql.actualitzar_estat_sensor(sensor["id"], "DEFECTUOS", mitjana, desviacio)
        registrar_i_notificar_anomalia(
            sensor,
            "FALLA_INCIAL",
            f"El senor ha fallat la validació incial de 30 lectures: {motiu}"
        )
        fitxers.generar_informe_incial(sensor, False, mitjana, desviacio, valor)
        print(f"Sensor {sensor['codi_sensor']} marcat com a DEFECTUÓS ({motiu}).")
    else:
        sql.actualitzar_estat_sensor(sensor["id"], "ACTIU", mitjana, desviacio)
        fitxers.generar_informe_incial(sensor, True, mitjana, desviacio, valor)
        print(f"Sensor {sensor['codi_sensor']} VALIDAT i marcat com a ACTIU (Mitjana: {mitjana:.2f}, Desv: {desviacio:.2f})")


def processar_nova_lectura(codi_sensor, valor, data_hora=None):
    # Actualitzar la lectura del sensor i comprovar si hi ha anomalies
    
    if data_hora == None:
        data_hora = datetime.strftime("%Y-%m-%d %H:%M:%S")
    
    sensor = sql.obtindre_sensor_codi(codi_sensor)

    if sensor == None:
        print(f"Lectura de sensor ignorada: {codi_sensor}")
        