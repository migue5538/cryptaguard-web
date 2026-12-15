from django.conf import settings


def site(request):
    attribution = getattr(request, "attribution", None)
    return {
        "CALENDLY_URL": settings.CALENDLY_URL,
        "SITE_URL": settings.SITE_URL,
        "attribution": attribution,
        "attribution_query": attribution.query if attribution else "",
        "SHOW_LEGAL_DRAFT_NOTICE": settings.SHOW_LEGAL_DRAFT_NOTICE,
    }
