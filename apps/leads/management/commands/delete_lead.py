from django.core.management.base import BaseCommand
from django.db import transaction

from apps.leads.models import Lead, PartnerInquiry
from apps.leads.security import mask_email


class Command(BaseCommand):
    help = (
        "Derecho de supresión: borra todos los leads y solicitudes de piloto de un correo, "
        "con sus consentimientos. Sin --yes solo muestra lo que borraría."
    )

    def add_arguments(self, parser):
        parser.add_argument("email")
        parser.add_argument("--yes", action="store_true", help="Borrar de verdad.")

    def handle(self, email, yes, **options):
        email = email.strip().lower()
        leads = Lead.objects.filter(email__iexact=email)
        inquiries = PartnerInquiry.objects.filter(email__iexact=email)
        n_leads, n_inq = leads.count(), inquiries.count()
        who = mask_email(email)
        if not n_leads and not n_inq:
            self.stdout.write(f"No hay datos de {who}.")
            return
        self.stdout.write(f"{who}: {n_leads} lead(s) y {n_inq} solicitud(es) de piloto.")
        if not yes:
            self.stdout.write("No se ha borrado nada. Repite con --yes para borrarlo.")
            return
        with transaction.atomic():
            leads.delete()
            inquiries.delete()
        # Los Scores asociados no contienen datos personales y se conservan para estadística.
        self.stdout.write(self.style.SUCCESS(f"Datos de {who} borrados."))
