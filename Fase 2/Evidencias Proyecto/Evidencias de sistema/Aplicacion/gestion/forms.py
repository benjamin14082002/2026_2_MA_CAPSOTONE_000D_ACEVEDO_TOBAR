import re
from django import forms
from .models import Cotizacion
from .validators import validar_rut


class CotizacionForm(forms.ModelForm):
    class Meta:
        model = Cotizacion
        fields = ["rut", "nombre_cliente", "telefono", "email", "mensaje"]

    def clean_rut(self):
        valor = self.cleaned_data["rut"]
        validar_rut(valor)
        limpio = re.sub(r"[.\-\s]", "", valor).upper()
        return f"{limpio[:-1]}-{limpio[-1]}"  # se guarda siempre como 12345678-9

    def clean_mensaje(self):
        mensaje = self.cleaned_data["mensaje"].strip()
        if len(mensaje) > 2000:
            raise forms.ValidationError("El mensaje es demasiado largo (máximo 2000 caracteres).")
        return mensaje