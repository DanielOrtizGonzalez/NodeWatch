### Gestió de fitxers i directoris que arriben dels sensors i que s'han de processar.

import sql
import os
import json
import csv
from datetime import datetime

carpeta_informes = "informes"

# Crearem aquesta funció per asegurar-nos de que el directori ja esta creat, sino es el cas que el crei.
def assegurar_carpeta():
    if not os.path.exists(carpeta_informes):
        os.makedirs(carpeta_informes)

# Crearem aquesta funció per crear l'informe del sensor.
def generar_informe_incial(sensor, resultat_validacio, mitjana, desviacio, lectures_valors):