# Base de datos — RAM SPA

- **Motor:** SQLite (en una primera etapa se usó MySQL sobre XAMPP; se migró a SQLite por problemas de configuración local. El ORM de Django permite volver a MySQL/PostgreSQL cambiando solo `DATABASES`).
- **esquema_ramspa.sql:** estructura de todas las tablas, generada a partir de las migraciones de Django.
- **db_demo.sqlite3:** base de ejemplo con 4 cotizaciones (una por estado) y RUT válidos. No contiene usuarios ni contraseñas.

Tablas principales:

| Tabla | Contenido |
|---|---|
| `gestion_cotizacion` | Solicitudes: RUT, cliente, contacto, mensaje, estado (Pendiente, En Proceso, Aprobado, No responde), fecha y socio asociado |
| `gestion_servicio` | Servicios ofrecidos por RAM SPA |
| `auth_user` | Administradores (superusuarios) y socios B2B |

Para usar la base de ejemplo: copiar `db_demo.sqlite3` a la carpeta `Aplicacion` con el nombre `db.sqlite3` y ejecutar `python manage.py createsuperuser`.
