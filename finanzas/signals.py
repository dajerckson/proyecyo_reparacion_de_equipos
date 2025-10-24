from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth import get_user_model

User = get_user_model()

# Señales para futuras integraciones con otros módulos
# Por ahora vacío para no afectar otros módulos