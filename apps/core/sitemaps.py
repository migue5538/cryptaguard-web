from django.conf import settings
from django.contrib.sitemaps import Sitemap
from django.urls import reverse


class StaticSitemap(Sitemap):
    changefreq = "monthly"
    protocol = "https" if settings.SITE_URL.startswith("https") else "http"

    def items(self):
        return [
            ("core:home", 1.0),
            ("score:intro", 0.9),
            ("core:services", 0.8),
            ("core:partners", 0.8),
            ("core:about", 0.5),
            ("core:contact", 0.5),
            ("core:incident", 0.4),
            ("core:legal_notice", 0.1),
            ("core:privacy", 0.1),
            ("core:cookies", 0.1),
        ]

    def location(self, item):
        return reverse(item[0])

    def priority(self, item):
        return item[1]
