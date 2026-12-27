# Verificación (fase 7)

Fecha: 15/12/2026. Todo se ejecuta en local; nada se ha desplegado.

## Pruebas automáticas

| Qué | Cómo | Resultado |
| --- | --- | --- |
| Unitarias e integración (motor, cuestionario, flujo, atribución, leads, admin, 2FA, cabeceras en test y en producción (HSTS, redirección a HTTPS), `check --deploy`, comandos, páginas) | `.\tasks.ps1 test` | 116 en verde |
| Lint y formato | `.\tasks.ps1 lint` | Sin avisos |
| Capturas de todas las páginas a 1.440 y 390 px, sin desbordes horizontales ni errores de consola | `.\tasks.ps1 screenshots` | 30 capturas en `docs/screenshots/` |
| Accesibilidad con axe-core local (WCAG 2.0/2.1/2.2 A y AA) en todas las páginas, el resultado y un formulario con errores | `.\tasks.ps1 e2e` | Sin violaciones |
| Recorrido completo con JS (móvil): enlace del despacho, 22 pasos, resultado, lead, correos, atribución en la BD | `.\tasks.ps1 e2e` | En verde |
| Recorrido sin JS: formulario largo, resultado, lead, confirmación | `.\tasks.ps1 e2e` | En verde |
| Vulnerabilidades conocidas en dependencias | `.\tasks.ps1 audit` | Ninguna |
| Contraste de la paleta (AA) | `python scripts/check_contrast.py` | Todos los pares pasan |

## Lighthouse 12 (móvil, configuración de producción con WhiteNoise y `DEBUG=False`)

| Página | Rendimiento | Accesibilidad | Buenas prácticas | SEO |
| --- | --- | --- | --- | --- |
| Inicio | 99 | 100* | 100 | 100 |
| Score | 100 | 100 | 100 | 100 |
| Servicios | 99 | 100 | 100 | 100 |
| Despachos | 100 | 100 | 100 | 100 |

\* Inicio dio 98 por un `h3` en la tarjeta de ejemplo sin `h2` previo; corregido.

Avisos que quedan, y por qué:

- **Compresión del HTML**: `runserver` no comprime. Los estáticos ya salen comprimidos (WhiteNoise, gzip y brotli). El HTML debe comprimirlo el proxy o la plataforma; no uso `GZipMiddleware` de Django porque comprimir HTML con el token CSRF expone a BREACH.
- **CSS que bloquea el renderizado** (unos 600 ms en 4G simulada): es un único `site.css` de unos 7 KiB comprimido con gzip (6 KiB con brotli). Partirlo o incrustar el CSS crítico obligaría a relajar la CSP (`style-src 'unsafe-inline'`), y no compensa.

## Revisión visual

Revisé las capturas una por una. Corregí:

- un importe partido en la tabla de ejemplo de Despachos (móvil);
- las tablas de privacidad, cookies y comparativa, que ahora se leen fila a fila en móvil;
- el `[TODO: CALENDLY_URL]` partido junto al botón;
- el doble espacio entre dos secciones grises seguidas;
- las tablas desplazables, que ahora se pueden enfocar con el teclado (lo detectó axe).

## Limpieza de patrones de plantilla (27/12/2026)

Repetidas las pruebas unitarias, de integración y de extremo a extremo (axe, recorridos con y sin JS, capturas a 1.440 y 390 px): 117 y 7 en verde. Lighthouse no se ha repetido, así que la tabla de arriba es anterior a estos cambios.
