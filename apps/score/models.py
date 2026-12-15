import uuid

from django.db import models
from django.urls import reverse


class ScoreSubmission(models.Model):
    class Level(models.TextChoices):
        BAJO = "bajo", "Bajo"
        MEDIO = "medio", "Medio"
        ALTO = "alto", "Alto"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    questionnaire_version = models.CharField("versión del cuestionario", max_length=20)
    answers = models.JSONField("respuestas")
    profile = models.JSONField("perfil", default=dict)
    risk_index = models.PositiveSmallIntegerField("índice de riesgo")
    level = models.CharField("nivel", max_length=10, choices=Level.choices)
    area_scores = models.JSONField("índice por área")
    top_exposures = models.JSONField("exposiciones principales")
    partner = models.ForeignKey(
        "leads.Partner",
        verbose_name="despacho",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="scores",
    )
    utm_source = models.CharField(max_length=100, blank=True)
    utm_medium = models.CharField(max_length=100, blank=True)
    utm_campaign = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField("fecha", auto_now_add=True, db_index=True)

    class Meta:
        verbose_name = "Score"
        verbose_name_plural = "Scores"
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["level"])]

    def __str__(self):
        return f"Score {self.risk_index} ({self.get_level_display()}) {self.created_at:%d/%m/%Y}"

    def get_absolute_url(self):
        return reverse("score:result", args=[self.pk])
