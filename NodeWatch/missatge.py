### Enviament de missatge al o als responsable dels sensors que han enviat dades incorrectes.

import sql
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

# Configuració de correu
SMTP_ACTIU = False # Canviar a True si es vol enviar correous reals.
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
EMAIL_EMISSOR = "nodewatch.alertes@gmail.com"
EMAIL_PASSWORD = "contrasenya"


def enviar_correu(destinatari, assumpte, cos_html):
    if not destinatari:
        print("[AVÍS] El sensor no té cap responsable amb correu assignat.")
        return False

    if not SMTP_ACTIU:
        print("\n" + "="*60)
        print(f"Per a: {destinatari}")
        print(f"Assumpte: {assumpte}")
        print(f"Missatge:\n{cos_html}")
        print("="*60 + "\n")
        return True

    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = assumpte
        msg["From"] = f"NodeWatch System <{EMAIL_EMISSOR}>"
        msg["To"] = destinatari
        msg.attach(MIMEText(cos_html, "html"))

        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            server.login(EMAIL_EMISSOR, EMAIL_PASSWORD)
            server.sendmail(EMAIL_EMISSOR, destinatari, msg.as_string())
        return True
    except Exception as e:
        print(f"No s'ha pogut enviar el correu a {destinatari}: {e}")
        return False

def enviar_alerta_sensor(sensor, tipus_error, descripcio, valor_detectat=None):
    destinari = sensor.get("responsable_email")
    data_actual = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    val_str = f"{valor_detectat}" if valor_detectat is not None else "N/A"

    assumpte = f"[Alerta NodeWatch] {tipus_error} al sensor {sensor['nom']} ({sensor['codi_sensor']})"

    cos = f"""
    <html>
        <body style="font-family: Arial, sans-serif; color: #333;">
          <h2 style="color: #d9534f;"> Anomalia detectada a NodeWatch</h2>
          <p>S'ha registrat una incidència en un dels dispositius monitoritzats:</p>
          <ul>
            <li><b>Sensor:</b> {sensor['nom']} (<code>{sensor['codi_sensor']}</code>)</li>
            <li><b>







    """