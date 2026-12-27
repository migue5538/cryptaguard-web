# Decisiones de diseño y técnicas

Están marcadas con **⚑** las que cambian o concretan el brief y conviene que reviséis.

## Plataforma

1. **⚑ SQLite en local, PostgreSQL en producción.** Lo pedisteis así para empezar. `DATABASE_URL` vale `sqlite:///db.sqlite3` en local; `docker-compose.yml` y producción usan PostgreSQL 16. El código no usa nada exclusivo de un motor (`JSONField` y `TruncWeek` funcionan en los dos), así que cambiar es solo cambiar la variable.
2. **Django 5.2 LTS** (soporte hasta abril de 2028). El brief pide 5.x. La 5.2 no trae CSP propia, así que uso **django-csp 4** con nonce.
3. **Python**: probado en local con 3.14; la imagen Docker usa 3.13-slim. **⚑ Docker no se ha podido probar** porque no está instalado en esta máquina. La orden `collectstatic` del Dockerfile sí se ha simulado con las mismas variables.
4. **Make no existe en Windows**: hay un `Makefile` y un `tasks.ps1` con las mismas tareas.
5. **Límite de peticiones en `DatabaseCache`.** La caché en memoria es por proceso y con varios workers de Gunicorn no limitaría nada; así no hace falta Redis. La IP se lee de `REMOTE_ADDR`, o de `X-Forwarded-For` según `TRUSTED_PROXY_COUNT`, para que un visitante no pueda falsearla.
6. **Un único `site.css`** en lugar de los varios archivos del plan (tokens, base, componentes, páginas). Es una sola petición de unos 7 KiB comprimido, y las secciones están separadas con comentarios.

## Atribución y datos

7. **⚑ Atribución sin cookie.** `?p=codigo` y las UTM viajan en la URL y en campos ocultos de los formularios (Score, Contacto, Despachos); el Score guarda el despacho y el lead lo hereda. Así la web solo usa cookies técnicas (CSRF, y la sesión solo en el admin) y no necesita banner. Contrapartida: si alguien entra por el enlace y vuelve otro día sin él, ya no se atribuye.
8. **Despachos y estados.** Un código inexistente o de un despacho **descartado** se ignora (y queda en el log). Solo los despachos en **piloto activo** aparecen como «te lo recomienda» en la presentación del Score; el resto de estados atribuye sin mostrarse.
9. **⚑ `Lead.snapshot_paid_at`** (fecha, opcional) para contar los Snapshots pagados. Si se contaran por estado, un lead que pasa de «Snapshot vendido» a «Cliente» dejaría de contar.
10. **`Lead.message`**: campo añadido para el mensaje del formulario de Contacto, que también crea un lead (origen «contacto»).
11. **Consentimientos de las solicitudes de piloto.** `Consent` tiene dos FK opcionales (lead o solicitud), con una restricción en la base de datos para que haya exactamente una, y una finalidad más: `contacto_solicitud`.
12. **IP con HMAC-SHA256** usando `IP_HASH_SALT` como clave, en lugar de SHA-256(sal + IP). Nunca se guarda la IP en claro.
13. **Correo al usuario solo si hay Score.** Quien pide el resultado recibe su resultado; quien escribe por Contacto solo genera el aviso interno.
14. **⚑ `purge_data` anonimiza los leads en lugar de borrarlos.** Quita nombre, empresa, correo, teléfono, mensaje, notas y los datos técnicos del consentimiento, y conserva origen, despacho, nivel y estado para las métricas. No toca leads que son o han sido clientes ni las solicitudes en piloto. Los Scores sin lead se borran pasados `SCORE_RETENTION_DAYS`.
15. **`delete_lead`** borra leads, solicitudes y consentimientos de un correo, y conserva los Scores asociados, que no contienen datos personales. Sin `--yes` solo muestra lo que borraría.
16. **⚑ Qué se comunica al despacho.** El brief no lo concreta y tiene implicaciones de protección de datos. Ahora mismo no se le comunica ningún dato personal (solo cifras agregadas en el admin) y la política de privacidad lo deja como `[TODO]`.

## Seguridad

17. **CSP estricta**: `default-src 'self'`, scripts solo propios o con nonce (el JSON-LD lleva nonce), sin estilos en línea en la web pública. **El admin de Django** necesita estilos en línea: solo en sus rutas se añade `style-src 'unsafe-inline'`; los scripts siguen igual de restringidos.
18. **⚑ `Permissions-Policy` sin `interest-cohort` ni `browsing-topics`.** Chrome las marca como error de consola por ser funciones retiradas o desconocidas. No aportan nada al no haber publicidad.
19. **Segundo factor (TOTP) en el admin y en las métricas**, con django-otp. En producción es obligatorio y no se puede desactivar; en local es opcional (`ADMIN_REQUIRE_2FA`). Se configura con `setup_2fa <usuario>`, que muestra un QR.
20. **Producción no arranca mal configurada**: faltan variables obligatorias, la clave es corta, `ADMIN_URL` es `admin/`, o el remitente, el buzón interno o el contacto de seguridad siguen en `[TODO]`.
21. **Spam descartado en silencio.** Si salta la trampa o el formulario se envía en menos de 3 segundos, se responde como si hubiera ido bien y no se guarda nada, para no dar pistas a los bots. En el Score, un envío así vuelve a la presentación.
22. **Sin compresión del HTML en Django** (`GZipMiddleware`): comprimir páginas con el token CSRF expone a BREACH. Los estáticos ya salen comprimidos con WhiteNoise; el HTML que lo comprima el proxy si se quiere.
23. **`robots.txt` no menciona el admin**, para no revelar su ruta; el admin responde con `X-Robots-Tag: noindex`.
24. **El resultado se abre con su URL (UUID aleatorio)**, sin login. No contiene datos personales, lleva `noindex` y `Cache-Control: private, no-store`.

## Diseño y contenido

25. **⚑ Color «medio» para texto `#8A5A12`.** El `#B7791F` del brief tiene un contraste de unos 3,6:1 sobre blanco, que no llega a AA para texto; se mantiene para barras y gráficos (donde basta 3:1). `scripts/check_contrast.py` comprueba todos los pares en los tests. Los bordes de campo usan `#76879A` por la misma razón.
26. **Tarjeta de ejemplo de la portada.** La línea «Asesoría, 25 personas · Índice 68 · Alto» del brief choca con la prohibición de cadenas con puntos medios, así que va en filas. El ejemplo sale de respuestas reales calculadas por el motor; un test comprueba que da 68, nivel alto y esas 3 exposiciones. Está marcada como «Ejemplo».
27. **Textos de las preguntas.** Mantienen el contenido del brief; añadí explicaciones breves donde aparece un término técnico (qué es phishing en A1, ransomware en C1, copia inmutable en C2) y una ayuda en A2 (SPF, DKIM y DMARC), siguiendo la regla de explicar los términos en la misma frase.
28. **⚑ Roles de los socios** en Quiénes somos: «Producto y contenidos» (Antonio), «Clientes y ventas» (Miguel A.) y «Alianzas con despachos» (Jesús). Los deduje del reparto de tareas del plan de campaña; apellidos y bios quedan en `[TODO]`.
29. **⚑ Aviso «Texto pendiente de revisión legal»** visible por defecto también en producción, hasta poner `SHOW_LEGAL_DRAFT_NOTICE=False`. Con ese mismo interruptor se ve `[TODO: CALENDLY_URL]` junto al botón de llamada si falta Calendly.
30. **Calendly** se abre en pestaña nueva con `utm_source=web` (o `score`, con el nivel en `utm_content`) para saber de dónde viene cada reserva. Sin `CALENDLY_URL`, el botón lleva a Contacto.
31. **Sin animaciones.** El índice y las barras del resultado se muestran directamente en su valor. Solo quedan las transiciones de los botones y de la barra de progreso del Score.
32. **Tablas en móvil**: privacidad, cookies y la comparativa de servicios se leen fila a fila, con la etiqueta de cada dato, en lugar de obligar a desplazarse en horizontal.
33. **Imagen OG e icono** generados con Playwright desde HTML con las fuentes propias (`scripts/build_brand_assets.py`). El logotipo es provisional y el pie lo dice.
34. **Capturas**: `docs/screenshots/` guarda solo las finales; las intermedias de cada fase están en el historial de git.

## Limpieza de patrones de plantilla

Revisión de la web con el catálogo de https://antiwebslop.com/patrones-de-slop. El catálogo solo da nombre y ejemplo de cada patrón; las soluciones son nuestras.

35. **Portada.** En lugar de tres pasos numerados se enseña una pregunta real (D1), cuánto riesgo suma cada respuesta y lo que sale en el resultado. Todo se lee del cuestionario vigente (`apps/core/examples.py`), y un test comprueba que coincide con la empresa de ejemplo. Se quitan la banda azul de despachos y el cierre que repetía el botón.
36. **Componentes retirados:** borde de color a un lado en los avisos, sombra de la tarjeta de ejemplo, círculos con iniciales en el equipo, números en círculo, listas de tildes e iconos de línea. La etiqueta de plantilla `icon` ya no existe.
37. **Estructura.** Cada sección usa la forma que pide su contenido (tabla, lista, texto), con titulares de sección más pequeños para que destaque el de la página. Las preguntas frecuentes están abiertas, y el pie queda en una línea de enlaces porque el menú ya está en la cabecera, que es fija.
38. **⚑ «Hacer el Score» en la cabecera es un enlace, no un botón**, para que cada página tenga una sola acción principal. Si en la campaña baja el número de Scores empezados, es lo primero que conviene probar a revertir.
39. **Textos.** Fuera las frases «No es X: es Y», los «sin compromiso» y los titulares de cinco líneas. No se ha añadido ningún dato nuevo.
40. **Lo que se mantiene a propósito:** la paleta y las tipografías del brief, los pasos numerados donde el orden importa (piloto e incidente) y el medidor del resultado, que representa un dato real.
