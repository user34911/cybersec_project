from django.apps import AppConfig


class LsecureConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'lsecure'

    def ready(self):
        import lsecure.signals