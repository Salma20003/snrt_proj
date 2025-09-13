import os
import sys

# Chemin vers le dossier de ton projet Django (adapter si besoin)
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Indiquer le module des settings
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "snrt_proj.settings")

import django
django.setup()

import time
from mongoengine import connect
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync

from dashboard.models import Equipement  # Ton modèle mongoengine

connect(db='dem_fm', host='localhost', port=27017)

def check_equipements():
    last_status = {}
    SEUIL_TEMP = 70  # température critique

    while True:
        for eq in Equipement.objects():

            # clé stable
            key = eq.IRD_ID
            temp = getattr(eq, 'caseTemperatureEventMaxValue0', None)

            if temp is None:
                continue

            status = 'TEMP_HAUTE' if temp > SEUIL_TEMP else 'OK'

            if key not in last_status or last_status[key] != status:
                last_status[key] = status
                data = {
                    "name": eq.name,
                    "IRD_ID": key,
                    "ip": eq.IPAddress,
                    "status": status,
                    "temp": temp
                }
                print(f"Changement détecté : {data}")
                channel_layer = get_channel_layer()
                async_to_sync(channel_layer.group_send)(
                    "dashboard_group",
                    {
                        "type": "send_update",
                        "data": data
                    }
                )
        time.sleep(5)

if __name__ == "__main__":
    print("🟢 Démarrage de la surveillance des équipements...")
    check_equipements()
