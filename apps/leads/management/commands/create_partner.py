from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.utils.text import slugify

from apps.leads.models import Partner


class Command(BaseCommand):
    help = 'Da de alta un despacho: create_partner "Nombre" codigo [--activo]'

    def add_arguments(self, parser):
        parser.add_argument("name")
        parser.add_argument("code")
        parser.add_argument("--email", default="")
        parser.add_argument("--contacto", default="")
        parser.add_argument(
            "--activo", action="store_true", help="Marca el despacho como piloto activo."
        )

    def handle(self, *args, **opts):
        code = slugify(opts["code"])
        if not code:
            raise CommandError("El código no es válido. Usa letras, números y guiones.")
        if Partner.objects.filter(code=code).exists():
            raise CommandError(f"Ya existe un despacho con el código «{code}».")
        partner = Partner.objects.create(
            name=opts["name"],
            code=code,
            contact_email=opts["email"],
            contact_name=opts["contacto"],
            status=Partner.Status.PILOTO_ACTIVO if opts["activo"] else Partner.Status.PROPUESTO,
        )
        self.stdout.write(self.style.SUCCESS(f"Despacho creado: {partner.name} ({partner.code})"))
        self.stdout.write(f"Enlace: {settings.SITE_URL}/score/?p={partner.code}")
