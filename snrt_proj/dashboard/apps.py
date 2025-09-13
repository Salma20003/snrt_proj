from django.apps import AppConfig
from mongoengine import connect

class DashboardConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'dashboard'

    def ready(self):
        # Connexion MongoDB
        connect(db='dem_fm', host='localhost', port=27017)
