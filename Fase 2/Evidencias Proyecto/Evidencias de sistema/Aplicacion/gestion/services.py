import secrets

from django.conf import settings
from django.contrib.auth.models import User
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils.text import slugify


def generar_username(nombre_empresa):
    base = slugify(nombre_empresa).replace("-", "_")[:15] or "socio"
    username = base
    while User.objects.filter(username=username).exists():
        username = f"{base}_{secrets.token_hex(2)}"
    return username


def generar_password():
    return secrets.token_urlsafe(9)


def enviar_credenciales(request, nombre_empresa, email, username, password):
    contexto = {
        "nombre_empresa": nombre_empresa,
        "username": username,
        "password": password,
        "url_portal": request.build_absolute_uri(reverse("inicio")),
    }
    send_mail(
        subject="Bienvenido a RAM SPA - Credenciales de Socio VIP",
        message=render_to_string("emails/credenciales_socio.txt", contexto),
        from_email=settings.EMAIL_HOST_USER or settings.DEFAULT_FROM_EMAIL,
        recipient_list=[email],
        html_message=render_to_string("emails/credenciales_socio.html", contexto),
        fail_silently=False,
    )