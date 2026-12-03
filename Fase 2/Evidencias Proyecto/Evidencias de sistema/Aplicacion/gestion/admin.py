from django.contrib import admin
from .models import Servicio, Cotizacion

admin.site.register(Servicio)


@admin.register(Cotizacion)
class CotizacionAdmin(admin.ModelAdmin):
    list_display = ("nombre_cliente", "rut", "estado", "socio", "fecha_creacion")
    list_filter = ("estado", "fecha_creacion")
    search_fields = ("nombre_cliente", "rut", "email")
    date_hierarchy = "fecha_creacion"