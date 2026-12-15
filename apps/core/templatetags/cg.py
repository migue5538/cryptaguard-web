from django import template
from django.utils.html import format_html
from django.utils.safestring import mark_safe

register = template.Library()

ICONS = {
    "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>',
    "key": '<circle cx="8" cy="15" r="4"/><path d="m11 12 8-8M16 7l2 2M14 9l2 2"/>',
    "database": '<ellipse cx="12" cy="6" rx="7" ry="2.5"/>'
    '<path d="M5 6v6c0 1.4 3.1 2.5 7 2.5s7-1.1 7-2.5V6'
    'M5 12v6c0 1.4 3.1 2.5 7 2.5s7-1.1 7-2.5v-6"/>',
    "card": '<rect x="3" y="6" width="18" height="12" rx="2"/><path d="M3 10h18M7 14.5h4"/>',
    "laptop": '<rect x="5" y="5" width="14" height="10" rx="1"/><path d="M3 18.5h18"/>',
    "folder": '<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8'
    'a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>',
    "clock": '<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/>',
    "phone": '<path d="M5 4h3l2 5-2 1.5a11 11 0 0 0 5.5 5.5L15 14l5 2v3a2 2 0 0 1-2 2A16 16 0 0 1 '
    '3 6a2 2 0 0 1 2-2z"/>',
    "info": '<circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 8h.01"/>',
    "alert": '<path d="M12 3.5 21.5 20h-19z"/><path d="M12 10v4.5M12 17.5h.01"/>',
}

AREA_ICONS = {
    "A": "mail",
    "B": "key",
    "C": "database",
    "D": "card",
    "E": "laptop",
    "F": "folder",
    "G": "clock",
}

LEVEL_LABELS = {"bajo": "Bajo", "medio": "Medio", "alto": "Alto"}


@register.simple_tag
def icon(name, css_class="icon"):
    paths = ICONS[AREA_ICONS.get(name, name)]
    return format_html(
        '<svg class="{}" viewBox="0 0 24 24" aria-hidden="true" focusable="false">{}</svg>',
        css_class,
        mark_safe(paths),  # noqa: S308 - rutas SVG constantes definidas arriba
    )


@register.filter
def level_label(level):
    return LEVEL_LABELS.get(level, level)


@register.filter
def area_level(value):
    from scoring.engine import level_for

    return level_for(int(value))


@register.simple_tag
def widget(field, **extra):
    """Renderiza el widget con aria-describedby (ayuda y error) y aria-invalid."""
    described = []
    if field.help_text:
        described.append(f"{field.auto_id}-ayuda")
    if field.errors:
        described.append(f"{field.auto_id}-error")
    attrs = dict(extra)
    if described:
        attrs["aria-describedby"] = " ".join(described)
    if field.errors:
        attrs["aria-invalid"] = "true"
    if field.field.required and not field.is_hidden:
        attrs["required"] = True
    return field.as_widget(attrs=attrs)


_JSON_ESCAPES = {ord(">"): "\\u003E", ord("<"): "\\u003C", ord("&"): "\\u0026"}


@register.simple_tag(takes_context=True)
def ld_json(context, data):
    """JSON-LD con el nonce de la CSP (no hay scripts en línea sin nonce)."""
    import json

    request = context.get("request")
    nonce = getattr(request, "csp_nonce", "") if request else ""
    payload = json.dumps(data, ensure_ascii=False).translate(_JSON_ESCAPES)
    return format_html(
        '<script type="application/ld+json" nonce="{}">{}</script>',
        nonce,
        mark_safe(payload),  # noqa: S308
    )
