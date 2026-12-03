# RAM SPA — Plataforma web B2B (versión final)

Aplicación Django (MVT) para RAM SpA: cotizaciones con validación de RUT (Módulo 11), panel de control para administradores, alta automática de socios con correo HTML y portal del socio.

## Requisitos
- Python 3.12 o 3.13
- Conexión a internet (Tailwind CSS se carga desde CDN)

## Instalación (Windows)
```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```
Abrir http://127.0.0.1:8000 · Inicio de sesión: http://127.0.0.1:8000/login/

## Correo (SMTP)
Las credenciales no se guardan en el código. Antes de `runserver`:
```
set EMAIL_HOST_USER=cuenta@gmail.com
set EMAIL_HOST_PASSWORD=contraseña_de_aplicacion_de_google
```
Sin estas variables, los correos se muestran en la consola.

## Pruebas
```
python manage.py test gestion
```

## Rutas principales
| Ruta | Uso |
|---|---|
| `/` | Página pública y formulario de cotización |
| `/login/` | Inicio de sesión |
| `/panel-control/` | Panel de administración (solo superusuarios) |
| `/portal-socio/` | Portal del socio |
| `/admin/` | Administrador de Django |

Base de datos: SQLite (`db.sqlite3`, se crea con `migrate` y no se sube al repositorio).
