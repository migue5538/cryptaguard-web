# CryptaGuard: web y Score de riesgo digital

Web corporativa de CryptaGuard con un **Score de riesgo gratuito**: 20 preguntas que dan a una pyme un índice de 0 a 100 y sus 3 exposiciones principales. Sirve a la campaña de 90 días con gestorías y asesorías: cada despacho tiene su enlace (`/score/?p=codigo`), y cada Score y cada lead quedan atribuidos al despacho que lo recomendó.

Stack: Django 5.2 LTS, PostgreSQL 16 (SQLite en local por ahora), CSS propio, JavaScript sin frameworks y con mejora progresiva (todo funciona sin JS), WhiteNoise y Gunicorn. Sin CDN ni peticiones a terceros.

## Estructura

```text
config/settings/     base, dev, test y prod (variables con django-environ)
scoring/             motor del Score en Python puro: questions.py (cuestionario versionado)
                     y engine.py (cálculo). No depende de Django.
apps/core/           páginas, legales, robots, sitemap, security.txt, middleware de atribución
                     y cabeceras, admin con 2FA, etiquetas de plantilla
apps/score/          formulario del Score, envío, resultado (modelo ScoreSubmission)
apps/leads/          Partner, Lead, Consent y PartnerInquiry; formularios, anti-spam, límites,
                     correos, admin, métricas y comandos de gestión
templates/           plantillas (includes/ con componentes; emails/ en texto y HTML)
static/              css/site.css, css/print.css, js/, fuentes propias, imágenes
tests/               unit/, integration/ y e2e/ (Playwright)
scripts/             check_contrast.py, build_brand_assets.py (OG e icono), shot.py
docs/                decisiones.md, verificacion.md, screenshots/
```

## Puesta en marcha local

### Sin Docker (Windows, la que se ha probado)

```powershell
py -m venv .venv   # Python 3.12 o superior (probado con 3.14; la imagen Docker usa 3.13)
.\.venv\Scripts\python -m pip install -r requirements.txt -r requirements-dev.txt
.\.venv\Scripts\python -m playwright install chromium
copy .env.example .env
.\tasks.ps1 dev
```

`.\tasks.ps1 dev` aplica las migraciones, crea la tabla de caché y arranca en http://127.0.0.1:8000. En Linux o Mac, lo mismo con `make dev` (o `PY=.venv/bin/python make dev`).

En otra terminal:

```powershell
.\.venv\Scripts\python manage.py createsuperuser
.\.venv\Scripts\python manage.py create_partner "Gestoría Demo" demo --activo
```

El admin está en `/gestion/` (o en el `ADMIN_URL` que pongas). Los correos salen por la consola del servidor.

### Con Docker (web + PostgreSQL 16)

```powershell
docker compose up --build
docker compose exec web python manage.py createsuperuser
docker compose exec web python manage.py create_partner "Gestoría Demo" demo --activo
```

No he podido probar Docker porque no está instalado en esta máquina: revisa que arranca antes de usarlo.

### Tareas

| Windows | Linux/Mac | Qué hace |
| --- | --- | --- |
| `.\tasks.ps1 dev` | `make dev` | Migra y arranca el servidor de desarrollo |
| `.\tasks.ps1 test` | `make test` | Tests unitarios y de integración |
| `.\tasks.ps1 lint` | `make lint` | ruff check y format --check |
| `.\tasks.ps1 e2e` | `make e2e` | Playwright: capturas, axe, recorridos con y sin JS |
| `.\tasks.ps1 screenshots` | `make screenshots` | Solo las capturas (en `docs/screenshots/`) |
| `.\tasks.ps1 audit` | `make audit` | pip-audit de las dependencias |

Nota para Windows: si `pip-audit` falla con «El nombre del archivo o la extensión es demasiado largo», reinstala tomli sin compilar: `.\.venv\Scripts\python -m pip install --force-reinstall --no-binary tomli tomli`.

## Variables de entorno

Todas están comentadas en [.env.example](.env.example). En producción son obligatorias `SECRET_KEY`, `DATABASE_URL`, `IP_HASH_SALT`, `EMAIL_HOST`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `ADMIN_URL`, `ALLOWED_HOSTS`, `DEFAULT_FROM_EMAIL`, `NOTIFY_EMAIL` y `SECURITY_CONTACT`: si falta alguna, o si `ADMIN_URL` es `admin/`, la aplicación no arranca.

| Variable | Para qué |
| --- | --- |
| `DJANGO_SETTINGS_MODULE` | `config.settings.dev` en local, `config.settings.prod` en el servidor |
| `SECRET_KEY` | Clave de Django, 50 caracteres o más en producción |
| `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS` | Dominios servidos y orígenes HTTPS de los formularios |
| `DATABASE_URL` | `sqlite:///db.sqlite3` en local; PostgreSQL 16 en producción |
| `ADMIN_URL` | Ruta del admin, terminada en `/` y nunca `admin/` |
| `ADMIN_REQUIRE_2FA` | Segundo factor en el admin; en producción siempre activo |
| `CALENDLY_URL` | Enlace de la llamada de 20 min (enlace externo, sin embed). Sin él, el botón lleva a Contacto |
| `NOTIFY_EMAIL` | Buzón interno que recibe cada lead y cada solicitud de piloto |
| `DEFAULT_FROM_EMAIL` | Remitente de los correos |
| `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `EMAIL_USE_TLS` | SMTP. En desarrollo los correos salen por consola |
| `IP_HASH_SALT` | Clave del HMAC de las IP de los consentimientos. No cambiarla una vez en producción |
| `POLICY_VERSION` | Versión de la política de privacidad que se guarda con cada consentimiento |
| `RETENTION_DAYS` | Días tras los que se anonimizan leads inactivos que no son clientes (730) |
| `SCORE_RETENTION_DAYS` | Días tras los que se borran Scores sin lead (180) |
| `SITE_URL` | URL pública sin `/` final (correos, sitemap, canonical, Open Graph) |
| `SECURITY_CONTACT` | Contacto de `/.well-known/security.txt`, p. ej. `mailto:seguridad@…` |
| `TRUSTED_PROXY_COUNT` | Proxies delante de la app: 0 sin proxy, 1 con un PaaS o nginx. Decide de dónde se lee la IP y si se confía en `X-Forwarded-Proto` |
| `SHOW_LEGAL_DRAFT_NOTICE` | Aviso «Texto pendiente de revisión legal» (`True` hasta la revisión legal) |
| `SECURE_SSL_REDIRECT`, `SECURE_HSTS_PRELOAD` | Ambas `True` por defecto en producción |

## Editar las preguntas y versionar el cuestionario

Todo el cuestionario está en [scoring/questions.py](scoring/questions.py): áreas, preguntas, peso (1, 2 o 3), opciones, título de la exposición, «por qué importa» y «qué hacer».

- **Corregir una errata** en un texto: edítalo en la versión actual. No cambia ningún cálculo.
- **Cambiar pesos, opciones, preguntas o áreas**: crea una versión nueva. Copia el cuestionario, añádelo a `QUESTIONNAIRES` con un nombre nuevo (p. ej. `"2027.1"`), haz los cambios en la copia y apunta `CURRENT_VERSION` a ella. Cada Score guarda su versión, así que los resultados antiguos se siguen mostrando con las preguntas con las que se hicieron.
- Después, ejecuta `.\tasks.ps1 test`: los tests de integridad comprueban que hay 20 preguntas con ids únicos, 7 áreas, factores válidos y todos los textos. Si cambias las respuestas de ejemplo de la portada (`EXAMPLE_ANSWERS`), su test comprueba que sigue dando 68, nivel alto y las mismas 3 exposiciones.

El cálculo está en [scoring/engine.py](scoring/engine.py) y su explicación para el público, en la página Quiénes somos.

## Dar de alta un despacho y generar su enlace

```powershell
.\.venv\Scripts\python manage.py create_partner "Asesoría López" asesoria-lopez --email info@asesorialopez.es --contacto "Marta López" --activo
```

El comando imprime el enlace: `SITE_URL/score/?p=asesoria-lopez`. También puedes crearlo en el admin (Despachos), donde se ve el enlace listo para copiar y el número de Scores, leads y Snapshots de cada uno.

- Solo los despachos en estado **piloto activo** aparecen como «te lo recomienda» en el Score. Los demás estados también atribuyen, salvo **descartado**, que se ignora.
- El código viaja en la URL y en los formularios (no hay cookies). Las UTM (`utm_source`, `utm_medium`, `utm_campaign`) se guardan igual.
- Las métricas por despacho y por semana están en `ADMIN_URL/metricas/`.

## Despliegue

Recomiendo un **PaaS con región en la UE (Fráncfort) y PostgreSQL gestionado en la misma región**. Con tres socios y sin nadie dedicado a sistemas, evita mantener un servidor, parches del sistema operativo, certificados y copias a mano. La alternativa es un VPS europeo con Docker Compose, un proxy con HTTPS automático y PostgreSQL en el propio VPS o gestionado. Es más barato, pero las copias, las actualizaciones y la monitorización pasan a ser vuestras.

Antes de elegir proveedor, comprueba en su web que tiene región en la UE para la app y para la base de datos, contrato de encargado del tratamiento (DPA) y copias automáticas de PostgreSQL con restauración a un punto en el tiempo.

Pasos con un PaaS:

1. Crea la base de datos PostgreSQL 16 gestionada en la región UE y apunta su URL.
2. Crea el servicio web desde este repositorio con el `Dockerfile` y la misma región. La imagen arranca Gunicorn en el puerto 8000 con usuario sin privilegios.
3. Configura las variables de entorno de producción (tabla anterior), con `DJANGO_SETTINGS_MODULE=config.settings.prod` y `TRUSTED_PROXY_COUNT=1`.
4. Como comando de publicación (release), o a mano la primera vez: `python manage.py migrate && python manage.py createcachetable`.
5. Crea el superusuario y su segundo factor: `python manage.py createsuperuser` y luego `python manage.py setup_2fa <usuario>` (escanea el QR con una app de autenticación).
6. Conecta el dominio. El PaaS emite el certificado HTTPS. Comprueba la redirección a HTTPS y la cabecera HSTS. `SECURE_HSTS_PRELOAD` está activo: antes de enviar el dominio a la lista de precarga, asegúrate de que todos los subdominios sirven HTTPS.
7. Programa `python manage.py purge_data` una vez al día con el planificador del PaaS (o con cron en un VPS). Usa `--dry-run` para ver qué haría.
8. **Copias de seguridad**: activa las copias automáticas diarias de la base de datos gestionada con al menos 7 días de retención, y haz una prueba de restauración antes de publicar. En un VPS: `pg_dump` diario, cifrado, a un almacenamiento en la UE distinto del servidor.

Supresión de datos a petición de una persona:

```powershell
python manage.py delete_lead persona@ejemplo.es        # muestra qué borraría
python manage.py delete_lead persona@ejemplo.es --yes  # lo borra
```

## Lista de comprobación antes de publicar

- [ ] Datos legales completos: titular, NIF, domicilio, correos de contacto y de privacidad, datos registrales.
- [ ] Revisión legal de aviso legal, privacidad, cookies y textos de consentimiento. Cuando esté hecha, poned `SHOW_LEGAL_DRAFT_NOTICE=False` para quitar el aviso «Texto pendiente de revisión legal».
- [ ] Decidir qué se comunica al despacho que recomienda el Score y reflejarlo en la política de privacidad.
- [ ] `CALENDLY_URL` configurada y probada (cuenta de empresa, en la UE si es posible).
- [ ] Correo SMTP configurado y probado: dominio verificado, SPF, DKIM y DMARC, y un envío real a un buzón vuestro.
- [ ] Dominio y `SITE_URL` definitivos, `ALLOWED_HOSTS` y `CSRF_TRUSTED_ORIGINS`.
- [ ] `security.txt` con un contacto real (`SECURITY_CONTACT`).
- [ ] `python manage.py check --deploy` sin avisos con las variables de producción.
- [ ] Segundo factor activado para todos los usuarios del admin.
- [ ] Copia de seguridad automática activa y una restauración probada.
- [ ] `purge_data` programado.
- [ ] Prueba real de extremo a extremo en producción: enlace de un despacho, Score completo, resultado, formulario de lead, correo recibido por el usuario y por el equipo, y el lead atribuido en el admin.
- [ ] Completar los `[TODO]` de la lista siguiente.

## `[TODO]` pendientes

Todos se ven en la web resaltados en amarillo.

| Dónde | Qué falta |
| --- | --- |
| Aviso legal | Razón social o nombre del titular, NIF, domicilio, correo de contacto, datos registrales (si procede), fuero aplicable (asesoría legal) |
| Privacidad | Titular, NIF, domicilio, correo de privacidad (2 veces), proveedores y país de alojamiento, base de datos y correo, servicio de reserva de llamadas y transferencias internacionales |
| Privacidad | Decidir qué se informa al despacho que recomendó el Score y con qué base jurídica (mientras tanto no se le comunica ningún dato personal) |
| Quiénes somos | Apellido y bio breve de Antonio, Miguel A. y Jesús; quién revisa las preguntas del Score |
| Servicios | Plazo de entrega orientativo del Snapshot |
| Contacto | Correo de contacto |
| Configuración | `CALENDLY_URL`, `NOTIFY_EMAIL`, `DEFAULT_FROM_EMAIL`, `SECURITY_CONTACT` (sin ellas, en desarrollo se ve `[TODO]`; en producción la app no arranca, salvo Calendly, que lleva a Contacto) |
| Marca | El logotipo es provisional (así lo indica el pie) |

Otras decisiones y desviaciones del brief, con su motivo: [docs/decisiones.md](docs/decisiones.md). Resultados de la verificación: [docs/verificacion.md](docs/verificacion.md).
