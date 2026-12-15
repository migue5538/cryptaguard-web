import logging

from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.urls import reverse

from .security import mask_email

logger = logging.getLogger(__name__)


def calendly_url(level="", source="score"):
    url = settings.CALENDLY_URL
    if not url.startswith("https://"):
        return ""
    sep = "&" if "?" in url else "?"
    query = f"utm_source={source}" + (f"&utm_content={level}" if level else "")
    return f"{url}{sep}{query}"


def _send(subject, template, context, to, reply_to=None):
    text = render_to_string(f"emails/{template}.txt", context)
    html = render_to_string(f"emails/{template}.html", context)
    message = EmailMultiAlternatives(
        subject=subject,
        body=text,
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=to,
        reply_to=reply_to,
    )
    message.attach_alternative(html, "text/html")
    message.send()


def _safe_send(*args, **kwargs):
    try:
        _send(*args, **kwargs)
        return True
    except Exception:
        logger.exception("Fallo al enviar el correo a %s", mask_email(kwargs["to"][0]))
        return False


def _admin_url(obj):
    meta = obj._meta
    return settings.SITE_URL + reverse(
        f"admin:{meta.app_label}_{meta.model_name}_change", args=[obj.pk]
    )


def send_lead_notifications(lead):
    score = lead.score
    context = {
        "lead": lead,
        "score": score,
        "site_url": settings.SITE_URL,
        "result_url": settings.SITE_URL + score.get_absolute_url() if score else "",
        "calendly_url": calendly_url(score.level if score else ""),
        "admin_url": _admin_url(lead),
    }
    if score:
        _safe_send(
            "Tu resultado del Score de CryptaGuard",
            "lead_result",
            context,
            to=[lead.email],
        )
    _safe_send(
        f"Nuevo lead: {lead.company}" + (f" ({score.get_level_display()})" if score else ""),
        "lead_internal",
        context,
        to=[settings.NOTIFY_EMAIL],
        reply_to=[lead.email],
    )


def send_inquiry_notifications(inquiry):
    context = {"inquiry": inquiry, "admin_url": _admin_url(inquiry)}
    _safe_send(
        f"Solicitud de piloto: {inquiry.firm_name}",
        "inquiry_internal",
        context,
        to=[settings.NOTIFY_EMAIL],
        reply_to=[inquiry.email],
    )
