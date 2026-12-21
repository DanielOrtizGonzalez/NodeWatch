### Codi Principal de NodeWatchimport

import sql
import control
import json
import time
import threading
import paho.mqtt.client as mqtt
import simulacio
import interfaç_grafica

# Fem la configuració incial de MQTT.
MQTT_BROKER = "broker.hivemq.com"
MQTT_PORT = 1883
MQTT_TOPIC = "nodewatch/sensores/#" # El "#" indica tots els sensors

# Aquesta funció s'executara cada cert temps per controlar els sensors.
def vigilant_desconnexions():
    while True:
        try:
            control.comprovar_sensors_desconnectats()
        except Exception as e:
            print(f"ERROR VIGILANT {e}")
        time.sleep(600)

# Aquesta funcio cridara automàticament quan ens connectem al MQTT.
def on_connect(client, userdata, falgs, reason_code, properties=None):
    if reason_code == 0:
        print(f"Connectat al MQTT ({MQTT_BROKER}).")
        client.subscribe(MQTT_TOPIC)
        print(f"Escoltant lectures al tema: {MQTT_TOPIC}.")
    else:
        print(f"Error de connexió MQTT. Codi: {reason_code}.")

# Aquesta funció cridara cada vegada que arribi una lectura nova d'un sensor.
def on_message(client, userdata, msg):
    try:
        payload = msg.payload.decode("utf-8")
        dades = json.loads(payload)

        codi_sensor = dades.get("codi_sensor")
        valor = dades.get("valor")
        data_hora = dades.get("data_hora")

        if codi_sensor is not None and valor is not None:
            control.processar_nova_lectura(codi_sensor, valor, data_hora)
        else:
            print(f"Missatge JSON incomplet rebut: {dades}.")

    except json.JSONDecodeError:
        print(f"El missatge rebut no és JSON vàlid: {msg.payload}.")
    except Exception as e:
        print(f"Error de processament missatge MQTT: {e}.")

# Funció per inciar el máquinari.
def iniciar():
    print("Iniciant NodeWatch...")

    # Incialitzem la base de dades.
    sql.inicialitzar_db()

    # Inicialitzem el que vigila els sensors.
    vigilant = threading.Thread(target=vigilant_desconnexions, daemon=True)
    vigilant.start()

    # Configurarem i connectarem amb MQTT.
    try:
        client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
        client.on_connect = on_connect
        client.on_message = on_message
        client.connect(MQTT_BROKER, MQTT_PORT, 60)
        client.loop_start()
    except Exception as e:
        print(f"No s'ha pogut connectar a MQTT: {e}")

    fil_simulacio = threading.Thread(
        target = simulacio.executar_simulació,
        kwargs = {"interval_segons": 3},
        daemon = True
    )
    fil_simulacio.start()

    if hasattr(interfaç_grafica, "iniciar_app"):
        interfaç_grafica.inciar_app()
    else:
        interfaç_grafica.pantalla_incial()
        interfaç_grafica.finestra.mainloop()

if __name__ == "__main__":
    iniciar()