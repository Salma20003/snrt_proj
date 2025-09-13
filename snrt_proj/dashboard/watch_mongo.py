import os
import sys
import time
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer

# Configuration Django
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "snrt_proj.settings")
import django
django.setup()

# ✅ Import correct du modèle
from dashboard.models import Incident

def check_equipment():
    last_status = {}
    print("🟢 Démarrage de la surveillance des incidents...")

    while True:
        for incident in Incident.objects.all():
            status = incident.etat
            if incident.id not in last_status or last_status[incident.id] != status:
                last_status[incident.id] = status

                data = {
                    "titre": incident.titre,
                    "ville": incident.ville,
                    "status": incident.etat,
                }

                # Envoi WebSocket
                channel_layer = get_channel_layer()
                async_to_sync(channel_layer.group_send)(
                    "dashboard_group",
                    {
                        "type": "send_update",
                        "data": data
                    }
                )
                print(f"🔄 Incident mis à jour : {data}")
        time.sleep(5)

if __name__ == "__main__":
    check_equipment()
