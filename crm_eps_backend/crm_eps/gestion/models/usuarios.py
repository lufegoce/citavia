from django.db import models
from django.contrib.auth.models import AbstractUser


class Usuario(AbstractUser):
    ROLES = [('admin', 'Administrador'), ('gestor', 'Gestor'), ('cliente', 'Cliente')]
    rol = models.CharField(max_length=20, choices=ROLES, default='gestor')
    telefono = models.CharField(max_length=20, blank=True)

    class Meta:
        verbose_name = 'Usuario'
        verbose_name_plural = 'Usuarios'
