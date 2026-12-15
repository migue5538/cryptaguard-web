from django.db import models
from django.db.models import Q

from scoring.profile import EMPLOYEE_CHOICES, NUM_CLIENTS_CHOICES, SECTOR_CHOICES


class Partner(models.Model):
    class Status(models.TextChoices):
        PROPUESTO = "propuesto", "Propuesto"
        PILOTO_ACTIVO = "piloto_activo", "Piloto activo"
        PAUSADO = "pausado", "Pausado"
        DESCARTADO = "descartado", "Descartado"

    name = models.CharField("nombre", max_length=150)
    code = models.SlugField(
        "código", max_length=50, unique=True, help_text="Valor de ?p= en el enlace."
    )
    contact_name = models.CharField("persona de contacto", max_length=150, blank=True)
    contact_email = models.EmailField("correo de contacto", blank=True)
    phone = models.CharField("teléfono", max_length=30, blank=True)
    status = models.CharField(
        "estado", max_length=20, choices=Status.choices, default=Status.PROPUESTO, db_index=True
    )
    notes = models.TextField("notas", blank=True)
    created_at = models.DateTimeField("alta", auto_now_add=True)

    class Meta:
        verbose_name = "despacho (partner)"
        verbose_name_plural = "despachos (partners)"
        ordering = ["name"]

    def __str__(self):
        return self.name

    @property
    def is_attributable(self):
        return self.status != self.Status.DESCARTADO


class Lead(models.Model):
    class Source(models.TextChoices):
        SCORE = "score", "Score"
        CONTACTO = "contacto", "Contacto"
        DESPACHO = "despacho", "Despacho"

    class Status(models.TextChoices):
        NUEVO = "nuevo", "Nuevo"
        LLAMADA_AGENDADA = "llamada_agendada", "Llamada agendada"
        SNAPSHOT_VENDIDO = "snapshot_vendido", "Snapshot vendido"
        CLIENTE = "cliente", "Cliente"
        DESCARTADO = "descartado", "Descartado"

    name = models.CharField("nombre", max_length=150)
    company = models.CharField("empresa", max_length=150)
    email = models.EmailField("correo", max_length=254)
    phone = models.CharField("teléfono", max_length=30, blank=True)
    employees = models.CharField("empleados", max_length=10, choices=EMPLOYEE_CHOICES, blank=True)
    sector = models.CharField("sector", max_length=20, choices=SECTOR_CHOICES, blank=True)
    message = models.TextField("mensaje", blank=True)
    score = models.ForeignKey(
        "score.ScoreSubmission",
        verbose_name="Score",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="leads",
    )
    partner = models.ForeignKey(
        Partner,
        verbose_name="despacho",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="leads",
    )
    source = models.CharField("origen", max_length=10, choices=Source.choices)
    status = models.CharField(
        "estado", max_length=20, choices=Status.choices, default=Status.NUEVO, db_index=True
    )
    snapshot_paid_at = models.DateField(
        "Snapshot cobrado el",
        null=True,
        blank=True,
        help_text="Fecha de cobro del Snapshot. Es lo que cuenta en las métricas.",
    )
    internal_notes = models.TextField("notas internas", blank=True)
    created_at = models.DateTimeField("fecha", auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField("actualizado", auto_now=True)

    class Meta:
        verbose_name = "lead"
        verbose_name_plural = "leads"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.company} ({self.name})"


class PartnerInquiry(models.Model):
    class Status(models.TextChoices):
        NUEVO = "nuevo", "Nuevo"
        CONTACTADO = "contactado", "Contactado"
        PILOTO = "piloto", "Piloto"
        DESCARTADO = "descartado", "Descartado"

    firm_name = models.CharField("despacho", max_length=150)
    contact_name = models.CharField("persona de contacto", max_length=150)
    email = models.EmailField("correo", max_length=254)
    phone = models.CharField("teléfono", max_length=30, blank=True)
    num_clients = models.CharField("nº de clientes", max_length=10, choices=NUM_CLIENTS_CHOICES)
    message = models.TextField("mensaje", blank=True)
    status = models.CharField(
        "estado", max_length=20, choices=Status.choices, default=Status.NUEVO, db_index=True
    )
    created_at = models.DateTimeField("fecha", auto_now_add=True, db_index=True)

    class Meta:
        verbose_name = "solicitud de piloto"
        verbose_name_plural = "solicitudes de piloto"
        ordering = ["-created_at"]

    def __str__(self):
        return self.firm_name


class Consent(models.Model):
    class Purpose(models.TextChoices):
        CONTACTO_RESULTADO = "contacto_resultado", "Recibir el resultado y ser contactado"
        COMUNICACIONES = "comunicaciones_comerciales", "Comunicaciones comerciales"
        CONTACTO_SOLICITUD = "contacto_solicitud", "Ser contactado sobre la solicitud"

    lead = models.ForeignKey(
        Lead, null=True, blank=True, on_delete=models.CASCADE, related_name="consents"
    )
    inquiry = models.ForeignKey(
        PartnerInquiry, null=True, blank=True, on_delete=models.CASCADE, related_name="consents"
    )
    purpose = models.CharField("finalidad", max_length=30, choices=Purpose.choices)
    granted = models.BooleanField("otorgado")
    text_shown = models.TextField("texto mostrado")
    policy_version = models.CharField("versión de la política", max_length=20)
    ip_hash = models.CharField("IP (HMAC)", max_length=64)
    user_agent = models.CharField("navegador", max_length=255, blank=True)
    created_at = models.DateTimeField("fecha", auto_now_add=True)

    class Meta:
        verbose_name = "consentimiento"
        verbose_name_plural = "consentimientos"
        ordering = ["-created_at"]
        constraints = [
            models.CheckConstraint(
                condition=(Q(lead__isnull=False) & Q(inquiry__isnull=True))
                | (Q(lead__isnull=True) & Q(inquiry__isnull=False)),
                name="consent_exactly_one_owner",
            )
        ]

    def __str__(self):
        return f"{self.get_purpose_display()}: {'sí' if self.granted else 'no'}"
