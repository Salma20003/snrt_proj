import json
import csv
from datetime import datetime, timezone
from django.shortcuts import render
from django.http import JsonResponse, HttpResponse
from django.views.decorators.http import require_GET
from .models import Equipement, EquipementIRD   # tes deux modèles MongoEngine

# -----------------------
# Helpers dates
# -----------------------
def _parse_creation_date_to_utc_naive(raw):
    if not raw:
        return None
    if isinstance(raw, datetime):
        return raw if raw.tzinfo is None else raw.astimezone(timezone.utc).replace(tzinfo=None)
    if isinstance(raw, str):
        s = raw.strip()
        if s.endswith("Z"):
            s = s[:-1] + "+00:00"
        try:
            dt = datetime.fromisoformat(s)
        except ValueError:
            return None
        return dt if dt.tzinfo is None else dt.astimezone(timezone.utc).replace(tzinfo=None)
    return None

def _to_iso_utc_string(dt_utc_naive):
    if not isinstance(dt_utc_naive, datetime):
        return None
    return dt_utc_naive.isoformat() + "Z"
def equipements_ird_api(request):
    data = list(EquipementIRD.objects().as_pymongo())  # récupère tous les documents
    for d in data:
        d['_id'] = str(d['_id'])  # convert ObjectId en string pour JSON
    return JsonResponse(data, safe=False)
# -----------------------
# API fusion Equipement / EquipementIRD
# -----------------------
@require_GET
def equipements_merged_api(request):
    equip_name = request.GET.get('name', '').strip()

    equips_ird = list(EquipementIRD.objects(name=equip_name).order_by('CreationDate')) if equip_name else list(EquipementIRD.objects.order_by('CreationDate'))
    equips = list(Equipement.objects(name=equip_name).order_by('CreationDate')) if equip_name else list(Equipement.objects.order_by('CreationDate'))

    merged_data = []

    for e_ird in equips_ird:
        e_dict = e_ird.to_mongo().to_dict()
        # Chercher un Equipement avec le même nom ET CreationDate proche
        matching_equips = [e for e in equips if e.name == e_dict['name']]
        if matching_equips:
            e_equ_dict = matching_equips[0].to_mongo().to_dict()
            champs_to_fill = [
                "tunerDatarate0", "asiDatarate0", "ipDatarate0",
                "audioBitRate1","audioBitRate2","audioBitRate3","audioBitRate4",
                "audioLevel1","audioLevel2","audioLevel3","audioLevel4"
            ]
            for champ in champs_to_fill:
                if not e_dict.get(champ):
                    e_dict[champ] = e_equ_dict.get(champ, 0)
        merged_data.append(e_dict)

    # Si aucun EquipementIRD trouvé, on prend les Equipement seuls
    if not merged_data:
        for e in equips:
            e_dict = e.to_mongo().to_dict()
            merged_data.append(e_dict)

    return JsonResponse(merged_data, safe=False)



# -----------------------
# API brut JSON Equipement
# -----------------------
def equipements_api(request):
    data = [e.to_mongo().to_dict() for e in Equipement.objects]
    return JsonResponse(data, safe=False)

# -----------------------
# Dashboard principal
# -----------------------
def equipements_dashboard(request):
    # On limite les objets pour éviter un trop gros JSON
    all_equips = list(Equipement.objects.order_by('-CreationDate')[:50])
    all_irds = list(EquipementIRD.objects.order_by('-CreationDate')[:50])

    # Calculer le nombre total réel
    total_equips_count = Equipement.objects.count()
    total_irds_count = EquipementIRD.objects.count()
    total_real_count = total_equips_count + total_irds_count

    # Pour le debug / console
    print("Total Equipements:", total_equips_count)
    print("Total EquipementIRD:", total_irds_count)
    print("Total réel:", total_real_count)

    # Liste unique des noms d'équipements pour le <select>
    equip_names = sorted({
        e.name for e in all_equips if getattr(e, "name", None)
    } | {
        e.name for e in all_irds if getattr(e, "name", None)
    })

    equipment_data = []
    temperature_data = []
    locked_count = {"locked": 0, "unlocked": 0}
    audio_status_count = {"alive": 0, "dead": 0}
    any_alarm_active = False

    for eq in all_equips:
        d = eq.to_mongo().to_dict()

        is_locked = d.get("locked")
        audio_status = d.get("audio_status")

        if is_locked in [True, "Locked", "locked", 1, "1"]:
            locked_count["locked"] += 1
        else:
            locked_count["unlocked"] += 1

        if audio_status in ["Alive", "alive", True, "ok"]:
            audio_status_count["alive"] += 1
        else:
            audio_status_count["dead"] += 1

        alarms_fields = {k: v for k, v in d.items() if "AlarmActive" in k}
        if any(bool(v) for v in alarms_fields.values()):
            any_alarm_active = True

        equipment_data.append({
        "CreationDate": d.get("CreationDate").isoformat() if isinstance(d.get("CreationDate"), datetime) else d.get("CreationDate"),
        "name": d.get("name"),
        "rfPowerValue0": d.get("rfPowerValue0"),
        "viterbiLdpcBerValue0": d.get("viterbiLdpcBerValue0"),
        "cnValue0": d.get("cnValue0"),
        "caseTemperature0": d.get("caseTemperature0"),
        # nouveaux champs
        "voltage": d.get("voltage", "N/A"),
        "current": d.get("current", "N/A"),
        "humidity": d.get("humidity", "N/A"),
       "tsIpPER0": d.get("tsIpPER0", 0),
"tsIpPLR0": d.get("tsIpPLR0", 0),
"tsIpBackupPER0": d.get("tsIpBackupPER0", 0),
"tsIpCombinedPER0": d.get("tsIpCombinedPER0", 0),
"tsIpBufferlevel10": d.get("tsIpBufferlevel10", 0),
"tsIpBufferlevel20": d.get("tsIpBufferlevel20", 0),
"tsIpBufferlevel30": d.get("tsIpBufferlevel30", 0),
"tsIpPacketDropped0": d.get("tsIpPacketDropped0", 0),
"tsIpPacketReordered0": d.get("tsIpPacketReordered0", 0),
"tsIpFecL0": d.get("tsIpFecL0", 0),
"tsIpFecD0": d.get("tsIpFecD0", 0),


        **alarms_fields
    })

        temperature_data.append({
            "name": d.get("name"),
            "temperature": d.get("caseTemperature0")
        })

    context = {
        "equipment_data_json": json.dumps(equipment_data, default=str),
        "temperature_data_json": json.dumps(temperature_data, default=str),
        "locked_unlocked_json": json.dumps(locked_count),
        "audio_status_json": json.dumps(audio_status_count),
        "any_alarm_active": any_alarm_active,
        "equip_names": equip_names,   # liste pour ton <select>
    }

    return render(request, 'dashboard/equipements.html', context)
def latest_ird_tsip(request):
    # Récupère le dernier document "IRD"
    latest_ird = EquipementIRD.objects.filter(name="IRD").order_by('-CreationDate').first()

    if not latest_ird:
        return JsonResponse({"error": "Aucune donnée disponible"}, status=404)

    data = {
        "tsIpPER0": latest_ird.tsIpPER0,
        "tsIpBackupPER0": latest_ird.tsIpBackupPER0,
        "tsIpCombinedPER0": latest_ird.tsIpCombinedPER0,
        "tsIpBufferlevel10": latest_ird.tsIpBufferlevel10,
        "tsIpBufferlevel20": latest_ird.tsIpBufferlevel20,
        "tsIpBufferlevel30": latest_ird.tsIpBufferlevel30,
        "tsIpPacketDropped0": latest_ird.tsIpPacketDropped0,
        "tsIpPacketReordered0": latest_ird.tsIpPacketReordered0,
        "tsIpFecL0": latest_ird.tsIpFecL0,
        "tsIpFecD0": latest_ird.tsIpFecD0
    }
    return JsonResponse(data)
# -----------------------
# Export CSV
# -----------------------
def export_equipment_csv(request):
    """
    Export CSV des principaux champs Equipement
    """
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="equipements.csv"'

    writer = csv.writer(response)
    writer.writerow(['CreationDate', 'name', 'rfPowerValue0', 'viterbiLdpcBerValue0', 'cnValue0', 'caseTemperature0'])

    for eq in Equipement.objects.all():
        writer.writerow([
            eq.CreationDate,
            eq.name,
            eq.rfPowerValue0,
            eq.viterbiLdpcBerValue0,
            eq.cnValue0,
            eq.caseTemperature0
        ])

    return response
