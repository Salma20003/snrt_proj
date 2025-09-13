from mongoengine import DynamicDocument, StringField, IntField, FloatField, BooleanField, DateTimeField

class EquipementIRD(DynamicDocument):
    id = IntField(primary_key=True)  # _id comme entier
    name = StringField()
    CreationDate = DateTimeField()

    # --- Débits / Audio (champs manquants dans ton modèle actuel) ---
    tunerDatarate0 = IntField()
    asiDatarate0 = IntField()
    ipDatarate0 = IntField()
    audioBitRate1 = IntField()
    audioBitRate2 = IntField()
    audioBitRate3 = IntField()
    audioBitRate4 = IntField()
    audioLevel1 = FloatField()
    audioLevel2 = FloatField()
    audioLevel3 = FloatField()
    audioLevel4 = FloatField()

    meta = {'collection': 'equipements_ird'}


class Equipement(DynamicDocument):
    id = IntField(primary_key=True)
    name = StringField()
    IRD_ID = IntField()
    IPAddress = StringField()
    ville = StringField()
    CreationDate = DateTimeField()

    # --- RF / CN ---
    rfPowerValue0 = FloatField()
    cnValue0 = FloatField()
    viterbiLdpcBerValue0 = FloatField()

    # --- Stockage ---
    storageFree = IntField()
    storageTotal = IntField()

    # --- Débits / Audio ---
    tunerDatarate0 = IntField()
    asiDatarate0 = IntField()
    ipDatarate0 = IntField()
    audioBitRate1 = IntField()
    audioBitRate2 = IntField()
    audioBitRate3 = IntField()
    audioBitRate4 = IntField()
    audioLevel1 = FloatField()
    audioLevel2 = FloatField()
    audioLevel3 = FloatField()
    audioLevel4 = FloatField()

    meta = {'collection': 'equipements'}
