from django import forms

from apps.leads.forms import AntiSpamMixin
from scoring.profile import EMPLOYEE_CHOICES, SECTOR_CHOICES

FIELD_PREFIX = "q_"


class ScoreForm(AntiSpamMixin):
    """Perfil + preguntas del cuestionario. Los campos se generan desde scoring.questions."""

    sector = forms.ChoiceField(
        label="¿A qué se dedica tu empresa?",
        choices=SECTOR_CHOICES,
        widget=forms.RadioSelect,
        error_messages={"required": "Elige el sector de tu empresa."},
    )
    employees = forms.ChoiceField(
        label="¿Cuántas personas trabajan en tu empresa?",
        choices=EMPLOYEE_CHOICES,
        widget=forms.RadioSelect,
        error_messages={"required": "Elige cuántas personas trabajan en tu empresa."},
    )
    p = forms.CharField(required=False, widget=forms.HiddenInput, max_length=50)
    utm_source = forms.CharField(required=False, widget=forms.HiddenInput, max_length=100)
    utm_medium = forms.CharField(required=False, widget=forms.HiddenInput, max_length=100)
    utm_campaign = forms.CharField(required=False, widget=forms.HiddenInput, max_length=100)

    def __init__(self, *args, questionnaire, **kwargs):
        super().__init__(*args, **kwargs)
        self.questionnaire = questionnaire
        for q in questionnaire.questions:
            self.fields[FIELD_PREFIX + q.id] = forms.ChoiceField(
                label=q.text,
                help_text=q.help,
                choices=[(o.id, o.text) for o in q.options],
                widget=forms.RadioSelect,
                error_messages={
                    "required": "Elige una respuesta. Si no lo sabes, marca «No lo sé».",
                    "invalid_choice": "Elige una de las respuestas de la lista.",
                },
            )

    def question_fields(self, area_id):
        return [self[FIELD_PREFIX + q.id] for q in self.questionnaire.questions_in(area_id)]

    @property
    def areas(self):
        return [(area, self.question_fields(area.id)) for area in self.questionnaire.areas]

    def answers(self):
        return {q.id: self.cleaned_data[FIELD_PREFIX + q.id] for q in self.questionnaire.questions}

    def profile(self):
        return {"sector": self.cleaned_data["sector"], "employees": self.cleaned_data["employees"]}
