from django import template
from django.utils.html import format_html
from django.utils.safestring import mark_safe

register = template.Library()

LEVEL_LABELS = {"bajo": "Bajo", "medio": "Medio", "alto": "Alto"}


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
