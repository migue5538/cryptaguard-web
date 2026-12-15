from datetime import timedelta

from django.conf import settings
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from apps.leads.models import Consent, Lead, PartnerInquiry
from apps.score.models import ScoreSubmission

# Leads que son o han sido clientes: se conservan mientras dure la relación.
CLIENT_STATUSES = {Lead.Status.SNAPSHOT_VENDIDO, Lead.Status.CLIENTE}


class Command(BaseCommand):
    help = (
        "Aplica los plazos de conservación: borra Scores sin lead pasados "
        "SCORE_RETENTION_DAYS y anonimiza leads y solicitudes inactivos pasados RETENTION_DAYS."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--dry-run", action="store_true", help="Solo cuenta lo que haría, sin tocar nada."
        )

    def handle(self, dry_run, **options):
        now = timezone.now()
        score_limit = now - timedelta(days=settings.SCORE_RETENTION_DAYS)
        lead_limit = now - timedelta(days=settings.RETENTION_DAYS)

        scores = ScoreSubmission.objects.filter(created_at__lt=score_limit, leads__isnull=True)
        leads = (
            Lead.objects.filter(updated_at__lt=lead_limit)
            .exclude(status__in=CLIENT_STATUSES)
            .exclude(snapshot_paid_at__isnull=False)
            .exclude(email__endswith="@anonimizado.invalid")
        )
        inquiries = PartnerInquiry.objects.filter(created_at__lt=lead_limit).exclude(
            status=PartnerInquiry.Status.PILOTO
        )
        counts = {
            "Scores sin lead a borrar": scores.count(),
            "Leads a anonimizar": leads.count(),
            "Solicitudes de piloto a borrar": inquiries.count(),
        }
        prefix = "[simulación] " if dry_run else ""
        for label, n in counts.items():
            self.stdout.write(f"{prefix}{label}: {n}")
        if dry_run:
            return

        with transaction.atomic():
            scores.delete()
            inquiries.delete()
            for lead in leads:
                anonymize(lead)
        self.stdout.write(self.style.SUCCESS("Plazos de conservación aplicados."))


def anonymize(lead):
    """Quita los datos personales y conserva lo agregado (fuente, despacho, nivel, estado)."""
    Consent.objects.filter(lead=lead).update(ip_hash="", user_agent="")
    lead.name = "Anonimizado"
    lead.company = "Anonimizado"
    lead.email = f"lead-{lead.pk}@anonimizado.invalid"
    lead.phone = ""
    lead.message = ""
    lead.internal_notes = ""
    lead.save()
