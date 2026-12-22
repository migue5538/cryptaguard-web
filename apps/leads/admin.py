import csv

from django.conf import settings
from django.contrib import admin
from django.db.models import Count, Q
from django.http import HttpResponse
from django.utils import timezone
from django.utils.html import format_html

from .models import Consent, Lead, Partner, PartnerInquiry

admin.site.site_header = "KryptaGuard: gestión"
admin.site.site_title = "KryptaGuard"
admin.site.index_title = "Leads, despachos y Scores"
admin.site.index_template = "admin/cg_index.html"


class ConsentInline(admin.TabularInline):
    model = Consent
    extra = 0
    can_delete = False
    fields = ("purpose", "granted", "policy_version", "created_at", "text_shown")
    readonly_fields = fields

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Partner)
class PartnerAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "code",
        "status",
        "n_scores",
        "n_leads",
        "n_snapshots",
        "partner_link",
        "created_at",
    )
    list_filter = ("status",)
    search_fields = ("name", "code", "contact_name", "contact_email")
    prepopulated_fields = {"code": ("name",)}
    readonly_fields = ("partner_link", "created_at")
    fields = (
        "name",
        "code",
        "partner_link",
        "status",
        "contact_name",
        "contact_email",
        "phone",
        "notes",
        "created_at",
    )

    def get_queryset(self, request):
        return (
            super()
            .get_queryset(request)
            .annotate(
                _scores=Count("scores", distinct=True),
                _leads=Count("leads", distinct=True),
                _snapshots=Count(
                    "leads", filter=Q(leads__snapshot_paid_at__isnull=False), distinct=True
                ),
            )
        )

    @admin.display(description="Scores", ordering="_scores")
    def n_scores(self, obj):
        return obj._scores

    @admin.display(description="Leads", ordering="_leads")
    def n_leads(self, obj):
        return obj._leads

    @admin.display(description="Snapshots", ordering="_snapshots")
    def n_snapshots(self, obj):
        return obj._snapshots

    @admin.display(description="Enlace del despacho")
    def partner_link(self, obj):
        if not obj.code:
            return "-"
        url = f"{settings.SITE_URL}/score/?p={obj.code}"
        return format_html(
            '<input type="text" readonly value="{}" size="{}" aria-label="Enlace de {}">',
            url,
            len(url),
            obj.name,
        )


class ScoreLevelFilter(admin.SimpleListFilter):
    title = "nivel del Score"
    parameter_name = "nivel"

    def lookups(self, request, model_admin):
        return [("bajo", "Bajo"), ("medio", "Medio"), ("alto", "Alto"), ("sin", "Sin Score")]

    def queryset(self, request, queryset):
        if self.value() == "sin":
            return queryset.filter(score__isnull=True)
        if self.value():
            return queryset.filter(score__level=self.value())
        return queryset


@admin.register(Lead)
class LeadAdmin(admin.ModelAdmin):
    list_display = (
        "company",
        "name",
        "score_level",
        "partner",
        "source",
        "status",
        "snapshot_paid_at",
        "created_at",
    )
    list_filter = ("status", "partner", ScoreLevelFilter, "source", "created_at")
    search_fields = ("company", "email", "name")
    list_select_related = ("score", "partner")
    readonly_fields = ("score", "source", "created_at", "updated_at")
    fields = (
        "company",
        "name",
        "email",
        "phone",
        "employees",
        "sector",
        "message",
        "partner",
        "score",
        "source",
        "status",
        "snapshot_paid_at",
        "internal_notes",
        "created_at",
        "updated_at",
    )
    inlines = [ConsentInline]
    actions = ["export_csv"]
    date_hierarchy = "created_at"

    @admin.display(description="Nivel", ordering="score__level")
    def score_level(self, obj):
        return obj.score.get_level_display() if obj.score else "-"

    @admin.action(description="Exportar CSV")
    def export_csv(self, request, queryset):
        response = HttpResponse(content_type="text/csv; charset=utf-8")
        stamp = timezone.localtime().strftime("%Y%m%d-%H%M")
        response["Content-Disposition"] = f'attachment; filename="leads-{stamp}.csv"'
        response.write("﻿")
        writer = csv.writer(response, delimiter=";")
        writer.writerow(
            [
                "fecha",
                "empresa",
                "nombre",
                "correo",
                "telefono",
                "empleados",
                "sector",
                "origen",
                "estado",
                "despacho",
                "indice",
                "nivel",
                "snapshot_cobrado",
            ]
        )
        for lead in queryset.select_related("score", "partner"):
            writer.writerow(
                [
                    timezone.localtime(lead.created_at).strftime("%Y-%m-%d %H:%M"),
                    *[
                        _csv_safe(v)
                        for v in (
                            lead.company,
                            lead.name,
                            lead.email,
                            lead.phone,
                            lead.get_employees_display(),
                            lead.get_sector_display(),
                        )
                    ],
                    lead.get_source_display(),
                    lead.get_status_display(),
                    _csv_safe(lead.partner.name) if lead.partner else "",
                    lead.score.risk_index if lead.score else "",
                    lead.score.get_level_display() if lead.score else "",
                    lead.snapshot_paid_at.isoformat() if lead.snapshot_paid_at else "",
                ]
            )
        return response


def _csv_safe(value):
    """Evita la inyección de fórmulas al abrir el CSV en una hoja de cálculo."""
    value = str(value or "")
    if value[:1] in ("=", "+", "-", "@", "\t", "\r"):
        return "'" + value
    return value


@admin.register(PartnerInquiry)
class PartnerInquiryAdmin(admin.ModelAdmin):
    list_display = ("firm_name", "contact_name", "email", "num_clients", "status", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("firm_name", "contact_name", "email")
    readonly_fields = ("created_at",)
    inlines = [ConsentInline]


@admin.register(Consent)
class ConsentAdmin(admin.ModelAdmin):
    list_display = ("purpose", "granted", "policy_version", "lead", "inquiry", "created_at")
    list_filter = ("purpose", "granted", "policy_version")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
