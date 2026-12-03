import re
from django.core.exceptions import ValidationError


def validar_rut(valor):
    rut = re.sub(r"[.\-\s]", "", valor).upper()
    if not re.fullmatch(r"\d{7,8}[\dK]", rut):
        raise ValidationError("RUT inválido. Formato: 12345678-9")

    cuerpo, dv = rut[:-1], rut[-1]
    suma = sum(int(d) * m for d, m in zip(reversed(cuerpo), [2, 3, 4, 5, 6, 7] * 2))
    esperado = 11 - suma % 11
    esperado = "0" if esperado == 11 else "K" if esperado == 10 else str(esperado)

    if dv != esperado:
        raise ValidationError("RUT inválido. Verifica el dígito verificador.")