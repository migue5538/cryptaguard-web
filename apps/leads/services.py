import logging

from django.conf import settings
from django.db import transaction

from . import consents
from .emails import send_inquiry_notifications, send_lead_notifications
from .models import Consent, Lead, PartnerInquiry
from .security import ip_hash, mask_email, user_agent

logger = logging.getLogger(__name__)


def _consent(request, purpose, granted, text, **owner):
    return Consent(
        purpose=purpose,
        granted=granted,
        text_shown=text,
        policy_version=settings.POLICY_VERSION,
        ip_hash=ip_hash(request),
        user_agent=user_agent(request),
        **owner,
    )


def create_lead(request, data, *, source, score=None, partner=None, contact_text):
    with transaction.atomic():
        profile = score.profile if score else {}
        lead = Lead.objects.create(
            name=data["name"],
            company=data["company"],
            email=data["email"],
            phone=data.get("phone", ""),
            employees=data.get("employees") or profile.get("employees", ""),
            sector=data.get("sector") or profile.get("sector", ""),
            message=data.get("message", ""),
            score=score,
            partner=partner or (score.partner if score else None),
            source=source,
        )
        Consent.objects.bulk_create(
            [
                _consent(
                    request,
                    Consent.Purpose.CONTACTO_RESULTADO,
                    True,
                    contact_text,
                    lead=lead,
                ),
                _consent(
                    request,
                    Consent.Purpose.COMUNICACIONES,
                    bool(data.get("consent_marketing")),
                    consents.MARKETING,
                    lead=lead,
                ),
            ]
        )
    logger.info("Lead %s creado (%s) para %s", lead.pk, source, mask_email(lead.email))
    send_lead_notifications(lead)
    return lead


def create_inquiry(request, data):
    with transaction.atomic():
        inquiry = PartnerInquiry.objects.create(
            firm_name=data["firm_name"],
            contact_name=data["contact_name"],
            email=data["email"],
            phone=data.get("phone", ""),
            num_clients=data["num_clients"],
            message=data.get("message", ""),
        )
        _consent(
            request,
            Consent.Purpose.CONTACTO_SOLICITUD,
            True,
            consents.CONTACT_REQUEST,
            inquiry=inquiry,
        ).save()
    logger.info("Solicitud de piloto %s de %s", inquiry.pk, mask_email(inquiry.email))
    send_inquiry_notifications(inquiry)
    return inquiry
