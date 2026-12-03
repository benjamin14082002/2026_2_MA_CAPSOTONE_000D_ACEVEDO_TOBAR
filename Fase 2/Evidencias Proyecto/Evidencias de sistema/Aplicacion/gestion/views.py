import logging

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth import update_session_auth_hash
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import transaction
from django.db.models import Count, Q

from .forms import CotizacionForm
from .models import Cotizacion
from .services import generar_username, generar_password, enviar_credenciales

logger = logging.getLogger(__name__)

def inicio(request):
    if request.method == 'POST':
        # Honeypot: las personas no ven este campo, los bots sí lo llenan
        if request.POST.get('website'):
            return redirect('inicio')

        form = CotizacionForm(request.POST)
        if form.is_valid():
            cotizacion = form.save(commit=False)
            cotizacion.socio = request.user if request.user.is_authenticated else None
            cotizacion.save()
            logger.info("Nueva cotización id=%s", cotizacion.pk)
            messages.success(
                request,
                "Cotización enviada correctamente. Nos pondremos en contacto a la brevedad.",
            )
            return redirect('inicio')

        for errores in form.errors.values():
            for error in errores:
                messages.error(request, error)
    else:
        form = CotizacionForm()

    return render(request, 'index.html', {'form': form})


@login_required
def portal_socio(request):
    if request.user.is_superuser:
        return redirect('panel_control')

    password_form = PasswordChangeForm(user=request.user)

    if request.method == 'POST':
        accion = request.POST.get('accion')

        if accion == 'nueva_cotizacion_socio':
            form = CotizacionForm(request.POST)
            if form.is_valid():
                cotizacion = form.save(commit=False)
                cotizacion.socio = request.user
                cotizacion.mensaje = f"[SOLICITUD SOCIO VIP] {cotizacion.mensaje}"
                cotizacion.save()
                messages.success(
                    request,
                    "Solicitud preferencial enviada. Quedó registrada en tu historial y en el panel de RAM SPA.",
                )
                return redirect('portal_socio')

            for errores in form.errors.values():
                for error in errores:
                    messages.error(request, error)

        elif accion == 'cambiar_password':
            password_form = PasswordChangeForm(user=request.user, data=request.POST)
            if password_form.is_valid():
                user = password_form.save()
                update_session_auth_hash(request, user)
                messages.success(
                    request,
                    "Tu contraseña se actualizó correctamente. Ya no necesitas usar la clave temporal.",
                )
                return redirect('portal_socio')
            else:
                messages.error(
                    request,
                    "Revisa los datos de contraseña: debe cumplir con los requisitos de seguridad.",
                )

    filtro = Q(socio=request.user)
    if request.user.email:
        filtro |= Q(email__iexact=request.user.email)
    mis_cotizaciones = Cotizacion.objects.filter(filtro)

    return render(
        request,
        'portal_socio.html',
        {
            'mis_cotizaciones': mis_cotizaciones,
            'password_form': password_form,
        },
    )


def es_admin(user):
    return user.is_superuser


@login_required
@user_passes_test(es_admin)
def panel_control(request):
    if request.method == 'POST':
        accion = request.POST.get('accion')

        if accion == 'cambiar_estado':
            cotizacion_id = request.POST.get('cotizacion_id')
            nuevo_estado = request.POST.get('nuevo_estado')
            if nuevo_estado not in Cotizacion.Estado.values:
                messages.error(request, "Estado no válido.")
            else:
                cotizacion = get_object_or_404(Cotizacion, id=cotizacion_id)
                cotizacion.estado = nuevo_estado
                cotizacion.save()
                messages.success(
                    request,
                    f"Estado de {cotizacion.nombre_cliente} actualizado a '{nuevo_estado}'.",
                )

        elif accion == 'eliminar_cotizacion':
            cotizacion_id = request.POST.get('cotizacion_id')
            cotizacion = get_object_or_404(Cotizacion, id=cotizacion_id)
            nombre = cotizacion.nombre_cliente
            cotizacion.delete()
            messages.success(request, f"Cotización de {nombre} eliminada.")

        elif accion == 'eliminar_socio':
            socio_id = request.POST.get('socio_id')
            socio = get_object_or_404(User, id=socio_id, is_superuser=False)
            nombre_usuario = socio.username
            socio.delete()
            messages.success(request, f"Socio '{nombre_usuario}' eliminado.")

        elif accion == 'generar_socio':
            nombre_empresa = (request.POST.get('nombre_empresa') or '').strip()
            email_socio = (request.POST.get('email_socio') or '').strip()

            try:
                validate_email(email_socio)
                correo_valido = True
            except ValidationError:
                correo_valido = False

            if not nombre_empresa or not correo_valido:
                messages.error(request, "Indica el nombre de la empresa y un correo válido.")
            elif User.objects.filter(email__iexact=email_socio, is_superuser=False).exists():
                messages.error(request, f"Ya existe un socio registrado con el correo {email_socio}.")
            else:
                username = generar_username(nombre_empresa)
                password = generar_password()
                try:
                    # Si el correo falla, se deshace la creación del usuario
                    with transaction.atomic():
                        User.objects.create_user(
                            username=username, email=email_socio, password=password
                        )
                        enviar_credenciales(request, nombre_empresa, email_socio, username, password)
                    logger.info("Socio creado: %s", username)
                    messages.success(
                        request,
                        f"Socio '{username}' creado y credenciales enviadas a {email_socio}.",
                    )
                except Exception:
                    logger.exception("Falló el envío de credenciales para el socio %s", username)
                    messages.error(
                        request,
                        "No se pudo enviar el correo, así que la cuenta NO fue creada. "
                        "Revisa el correo ingresado y la configuración de correo, e inténtalo de nuevo.",
                    )

        
        return redirect('panel_control')

    cotizaciones = Cotizacion.objects.all()
    socios = User.objects.filter(is_superuser=False)

    stats = Cotizacion.objects.aggregate(
        total=Count("id"),
        pendientes=Count("id", filter=Q(estado=Cotizacion.Estado.PENDIENTE)),
        aprobadas=Count("id", filter=Q(estado=Cotizacion.Estado.APROBADO)),
    )
    total_cotizaciones = stats["total"]
    cotizaciones_pendientes = stats["pendientes"]
    cotizaciones_aprobadas = stats["aprobadas"]

    return render(request, 'panel_control.html', {
        'cotizaciones': cotizaciones,
        'socios': socios,
        'total_cotizaciones': total_cotizaciones,
        'cotizaciones_pendientes': cotizaciones_pendientes,
        'cotizaciones_aprobadas': cotizaciones_aprobadas,
    })