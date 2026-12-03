from django.conf import settings
from django.db import models
from .validators import validar_rut


class Servicio(models.Model):
    nombre = models.CharField(max_length=150)
    descripcion = models.TextField()

    def __str__(self):
        return self.nombre


class Cotizacion(models.Model):
    class Estado(models.TextChoices):
        PENDIENTE = "Pendiente", "Pendiente"
        EN_PROCESO = "En Proceso", "En Proceso"
        APROBADO = "Aprobado", "Aprobado"
        NO_RESPONDE = "No responde", "No responde"

    socio = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="cotizaciones",
    )
    rut = models.CharField(max_length=12, verbose_name="RUT del Cliente", validators=[validar_rut])
    nombre_cliente = models.CharField(max_length=150)
    telefono = models.CharField(max_length=20)
    email = models.EmailField()
    mensaje = models.TextField()
    estado = models.CharField(
        max_length=50,
        choices=Estado.choices,
        default=Estado.PENDIENTE,
        db_index=True,
    )
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-fecha_creacion"]

    def __str__(self):
        return f"Cotización de {self.nombre_cliente} ({self.rut})"