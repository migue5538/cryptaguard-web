"""Contenido estructurado compartido por plantillas y datos estructurados (JSON-LD)."""

from django.conf import settings
from django.templatetags.static import static

FAQ = [
    (
        "¿Sustituye a mi informático o a mi proveedor de IT?",
        "No. Tu informático se ocupa de que los equipos funcionen; nosotros medimos el riesgo "
        "en términos de negocio y te decimos qué priorizar. Muchas de las acciones del plan las "
        "ejecutará él, y le facilitamos una lista clara para hacerlo.",
    ),
    (
        "¿Es una auditoría?",
        "No. El Score es orientativo y se basa en tus respuestas. El Snapshot y el Assessment "
        "profundizan más, pero tampoco son auditorías de certificación ni garantizan la "
        "seguridad de tu empresa: te dicen dónde estás expuesto y qué corregir primero.",
    ),
    (
        "¿Qué datos necesitáis?",
        "Para el Score, solo tus respuestas: no pedimos datos personales para darte el "
        "resultado. Para el Snapshot y el Assessment, una conversación con quien lleva la "
        "gestión y, si hace falta, con tu proveedor de IT. No necesitamos contraseñas ni acceso "
        "a tus sistemas.",
    ),
    (
        "¿Cómo tratáis mis datos?",
        "Solo los usamos para enviarte el resultado y contactarte sobre él, y para "
        "comunicaciones comerciales si lo aceptas aparte. Los detalles, plazos y derechos están "
        "en la política de privacidad.",
    ),
    (
        "¿Cuánto tiempo me lleva?",
        "El Score, unos 15 minutos. La llamada de revisión, 20 minutos. El Snapshot requiere "
        "una conversación de alrededor de una hora; el Assessment, varias entrevistas cortas "
        "repartidas en pocas semanas.",
    ),
    (
        "¿Y si quiero contratar un ciberseguro?",
        "Te ayudamos a documentar tu riesgo si quieres contratar un ciberseguro. No vendemos "
        "seguros ni cobramos comisiones de aseguradoras.",
    ),
]


def organization():
    return {
        "@context": "https://schema.org",
        "@type": "Organization",
        "name": "KryptaGuard",
        "url": settings.SITE_URL + "/",
        "logo": settings.SITE_URL + static("img/apple-touch-icon.png"),
        "description": "Gestión de ciberriesgo para pymes: medimos el riesgo digital en "
        "términos de impacto económico y decimos qué corregir primero.",
        "areaServed": "ES",
    }


def services_ld():
    provider = {"@type": "Organization", "name": "KryptaGuard", "url": settings.SITE_URL + "/"}
    return [
        {
            "@context": "https://schema.org",
            "@type": "Service",
            "name": name,
            "serviceType": "Evaluación de riesgo digital",
            "provider": provider,
            "areaServed": "ES",
            "description": description,
            "offers": {"@type": "Offer", "priceCurrency": "EUR", **price},
        }
        for name, description, price in [
            (
                "Snapshot",
                "Informe de riesgo priorizado con 3 acciones concretas y llamada de revisión.",
                {"price": "249"},
            ),
            (
                "Assessment",
                "Evaluación con entrevistas guiadas, alcance cerrado y plan de acción a 90 días.",
                {
                    "priceSpecification": {
                        "@type": "PriceSpecification",
                        "minPrice": "750",
                        "maxPrice": "1500",
                        "priceCurrency": "EUR",
                    }
                },
            ),
        ]
    ]


def faq_ld():
    return {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": q,
                "acceptedAnswer": {"@type": "Answer", "text": a},
            }
            for q, a in FAQ
        ],
    }
