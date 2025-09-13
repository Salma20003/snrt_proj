import pandas as pd

def verifier_anomalies(row):
    if row['caseTemperatureEventMaxValue0'] != 70:
        return True
    if row['tunerRfPowerEventValue0'] != -40:
        return True
    if row['berEventValue0'] != 0:
        return True
    if row['ldPcEventValue0'] != 0:
        return True
    # ➕ ajoute toutes les règles de ton dataset
    return False

def detecter_anomalies(df):
    df['anomalie'] = df.apply(verifier_anomalies, axis=1)
    anomalies = df[df['anomalie'] == True]
    return anomalies
