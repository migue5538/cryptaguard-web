from django.conf import settings

from apps.leads.emails import calendly_url


def site(request):
    attribution = getattr(request, "attribution", None)
    return {
        "CALENDLY_LINK": calendly_url(source="web"),
        "SITE_URL": settings.SITE_URL,
        "attribution": attribution,
        "attribution_query": attribution.query if attribution else "",
        "SHOW_LEGAL_DRAFT_NOTICE": settings.SHOW_LEGAL_DRAFT_NOTICE,
        "POLICY_VERSION": settings.POLICY_VERSION,
        "RETENTION_DAYS": settings.RETENTION_DAYS,
        "SCORE_RETENTION_DAYS": settings.SCORE_RETENTION_DAYS,
    }
