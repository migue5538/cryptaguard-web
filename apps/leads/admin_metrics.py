from datetime import timedelta

from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Count, Q
from django.db.models.functions import TruncWeek
from django.shortcuts import render
from django.utils import timezone

from apps.score.models import ScoreSubmission

from .models import Lead, Partner


def _pct(part, total):
    return f"{100 * part / total:.0f} %" if total else "-"


@staff_member_required
def metrics(request):
    since = timezone.now() - timedelta(weeks=12)
    scores = ScoreSubmission.objects.all()
    total_scores = scores.count()
    scores_with_lead = scores.filter(leads__isnull=False).distinct().count()

    by_week = (
        scores.filter(created_at__gte=since)
        .annotate(week=TruncWeek("created_at"))
        .values("week")
        .annotate(
            total=Count("id", distinct=True),
            partner=Count("id", filter=Q(partner__isnull=False), distinct=True),
        )
        .order_by("-week")
    )
    by_level = {row["level"]: row["n"] for row in scores.values("level").annotate(n=Count("id"))}
    levels = [(label, by_level.get(value, 0)) for value, label in ScoreSubmission.Level.choices]

    partners = []
    for p in Partner.objects.annotate(
        n_scores=Count("scores", distinct=True),
        n_scores_lead=Count("scores", filter=Q(scores__leads__isnull=False), distinct=True),
        n_leads=Count("leads", distinct=True),
        n_snapshots=Count("leads", filter=Q(leads__snapshot_paid_at__isnull=False), distinct=True),
    ).order_by("-n_scores", "name"):
        partners.append(
            {
                "name": p.name,
                "status": p.get_status_display(),
                "scores": p.n_scores,
                "leads": p.n_leads,
                "conversion": _pct(p.n_scores_lead, p.n_scores),
                "snapshots": p.n_snapshots,
            }
        )
    direct_scores = scores.filter(partner__isnull=True)
    direct_with_lead = direct_scores.filter(leads__isnull=False).distinct().count()
    direct = {
        "scores": direct_scores.count(),
        "conversion": _pct(direct_with_lead, direct_scores.count()),
    }

    by_status = {r["status"]: r["n"] for r in Lead.objects.values("status").annotate(n=Count("id"))}
    statuses = [(label, by_status.get(value, 0)) for value, label in Lead.Status.choices]

    context = {
        "title": "Métricas",
        "total_scores": total_scores,
        "partner_scores": scores.filter(partner__isnull=False).count(),
        "conversion": _pct(scores_with_lead, total_scores),
        "snapshots": Lead.objects.filter(snapshot_paid_at__isnull=False).count(),
        "by_week": by_week,
        "levels": levels,
        "partners": partners,
        "direct": direct,
        "statuses": statuses,
    }
    return render(request, "admin/metrics.html", context)
