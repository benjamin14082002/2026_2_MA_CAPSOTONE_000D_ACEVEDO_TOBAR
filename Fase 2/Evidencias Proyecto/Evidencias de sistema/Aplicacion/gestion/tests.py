from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from .models import Cotizacion
from .validators import validar_rut
from unittest.mock import patch
from django.core import mail

DATOS_VALIDOS = {
    "rut": "12.345.678-5",
    "nombre_cliente": "Cliente Prueba",
    "telefono": "+56912345678",
    "email": "cliente@correo.cl",
    "mensaje": "Pulido de 40 m2 en Maipú",
}


class ValidadorRutTests(TestCase):
    def test_rut_valido(self):
        validar_rut("12345678-5")
        validar_rut("12.345.678-5")

    def test_rut_con_k(self):
        validar_rut("12345670-K")
        validar_rut("12345670-k")

    def test_rut_invalido(self):
        with self.assertRaises(ValidationError):
            validar_rut("12345678-0")


class CotizacionTests(TestCase):
    def test_cotizacion_valida_se_guarda_con_rut_normalizado(self):
        self.client.post(reverse("inicio"), DATOS_VALIDOS)
        self.assertEqual(Cotizacion.objects.count(), 1)
        self.assertEqual(Cotizacion.objects.first().rut, "12345678-5")

    def test_rut_invalido_no_crea_cotizacion(self):
        self.client.post(reverse("inicio"), {**DATOS_VALIDOS, "rut": "12345678-0"})
        self.assertEqual(Cotizacion.objects.count(), 0)

    def test_honeypot_bloquea_bots(self):
        self.client.post(reverse("inicio"), {**DATOS_VALIDOS, "website": "spam.com"})
        self.assertEqual(Cotizacion.objects.count(), 0)


class PermisosTests(TestCase):
    def setUp(self):
        self.socio = User.objects.create_user("socio1", "a@a.cl", "clave-segura-1")

    def test_socio_no_entra_al_panel(self):
        self.client.force_login(self.socio)
        respuesta = self.client.get(reverse("panel_control"))
        self.assertNotEqual(respuesta.status_code, 200)

    def test_socio_no_ve_cotizaciones_ajenas(self):
        Cotizacion.objects.create(
            rut="12345678-5", nombre_cliente="Otro", telefono="1",
            email="otro@x.cl", mensaje="x",
        )
        self.client.force_login(self.socio)
        respuesta = self.client.get(reverse("portal_socio"))
        self.assertEqual(len(respuesta.context["mis_cotizaciones"]), 0)


class GenerarSocioTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser("admin", "admin@ramspa.cl", "clave-segura-2")
        self.client.force_login(self.admin)
        self.datos = {
            "accion": "generar_socio",
            "nombre_empresa": "Constructora Sur",
            "email_socio": "socio@empresa.cl",
        }

    def test_crea_socio_y_envia_correo(self):
        self.client.post(reverse("panel_control"), self.datos)
        self.assertTrue(User.objects.filter(email="socio@empresa.cl").exists())
        self.assertEqual(len(mail.outbox), 1)
        html = mail.outbox[0].alternatives[0][0]
        self.assertNotIn("127.0.0.1", html)

    def test_si_falla_el_correo_no_queda_usuario_huerfano(self):
        with patch("gestion.views.enviar_credenciales", side_effect=Exception("SMTP caído")):
            self.client.post(reverse("panel_control"), self.datos)
        self.assertFalse(User.objects.filter(email="socio@empresa.cl").exists())

    def test_correo_invalido_no_crea_socio(self):
        self.client.post(reverse("panel_control"), {**self.datos, "email_socio": "no-es-correo"})
        self.assertEqual(User.objects.filter(is_superuser=False).count(), 0)

    def test_no_duplica_socio_con_mismo_correo(self):
        self.client.post(reverse("panel_control"), self.datos)
        self.client.post(reverse("panel_control"), self.datos)
        self.assertEqual(User.objects.filter(email="socio@empresa.cl").count(), 1)

class PaginasTests(TestCase):
    def test_paginas_publicas_cargan(self):
        for nombre in ["inicio", "login"]:
            with self.subTest(pagina=nombre):
                self.assertEqual(self.client.get(reverse(nombre)).status_code, 200)

    def test_login_con_clave_incorrecta_muestra_error(self):
        User.objects.create_user("soc2", "soc2@x.cl", "clave-segura-1")
        respuesta = self.client.post(reverse("login"), {"username": "soc2", "password": "mala"})
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "incorrectos")

    def test_panel_carga_para_admin(self):
        admin = User.objects.create_superuser("adm", "adm@x.cl", "clave-segura-2")
        self.client.force_login(admin)
        self.assertEqual(self.client.get(reverse("panel_control")).status_code, 200)

    def test_portal_carga_para_socio(self):
        socio = User.objects.create_user("soc", "soc@x.cl", "clave-segura-1")
        self.client.force_login(socio)
        self.assertEqual(self.client.get(reverse("portal_socio")).status_code, 200)