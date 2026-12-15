from django import forms

from scoring.profile import EMPLOYEE_CHOICES, NUM_CLIENTS_CHOICES, SECTOR_CHOICES

from . import consents


class AntiSpamMixin(forms.Form):
    """Campo trampa `website` y marca de tiempo firmada `ts` (los valida antispam.is_spam)."""

    website = forms.CharField(required=False, label="Deja este campo vacío")
    ts = forms.CharField(required=False, widget=forms.HiddenInput)


def clean_email_value(value):
    return value.strip().lower()


class BaseContactForm(AntiSpamMixin):
    name = forms.CharField(
        label="Nombre",
        max_length=150,
        error_messages={"required": "Escribe tu nombre."},
        widget=forms.TextInput(attrs={"autocomplete": "name"}),
    )
    email = forms.EmailField(
        label="Correo",
        max_length=254,
        error_messages={
            "required": "Escribe tu correo.",
            "invalid": "Escribe un correo con el formato nombre@empresa.es.",
        },
        widget=forms.EmailInput(attrs={"autocomplete": "email"}),
    )
    phone = forms.RegexField(
        label="Teléfono (opcional)",
        regex=r"^[0-9 +().-]{6,30}$",
        max_length=30,
        required=False,
        error_messages={"invalid": "Escribe solo números, espacios y el prefijo (+34)."},
        widget=forms.TextInput(attrs={"autocomplete": "tel", "inputmode": "tel"}),
    )

    def clean_email(self):
        return clean_email_value(self.cleaned_data["email"])


class ResultLeadForm(BaseContactForm):
    company = forms.CharField(
        label="Empresa",
        max_length=150,
        error_messages={"required": "Escribe el nombre de tu empresa."},
        widget=forms.TextInput(attrs={"autocomplete": "organization"}),
    )
    consent_contact = forms.BooleanField(
        label=consents.CONTACT_RESULT,
        error_messages={
            "required": "Marca esta casilla para que podamos enviarte el resultado.",
        },
    )
    consent_marketing = forms.BooleanField(label=consents.MARKETING, required=False)

    field_order = ["name", "company", "email", "phone", "consent_contact", "consent_marketing"]


class ContactForm(BaseContactForm):
    company = forms.CharField(
        label="Empresa",
        max_length=150,
        error_messages={"required": "Escribe el nombre de tu empresa."},
        widget=forms.TextInput(attrs={"autocomplete": "organization"}),
    )
    employees = forms.ChoiceField(
        label="Nº de empleados (opcional)",
        choices=[("", "Elige una opción"), *EMPLOYEE_CHOICES],
        required=False,
    )
    sector = forms.ChoiceField(
        label="Sector (opcional)",
        choices=[("", "Elige una opción"), *SECTOR_CHOICES],
        required=False,
    )
    message = forms.CharField(
        label="Mensaje",
        max_length=3000,
        error_messages={
            "required": "Escribe tu mensaje.",
            "max_length": "El mensaje no puede pasar de 3.000 caracteres.",
        },
        widget=forms.Textarea(attrs={"rows": 6}),
    )
    consent_contact = forms.BooleanField(
        label=consents.CONTACT_REQUEST,
        error_messages={"required": "Marca esta casilla para que podamos responderte."},
    )
    consent_marketing = forms.BooleanField(label=consents.MARKETING, required=False)

    field_order = [
        "name",
        "company",
        "email",
        "phone",
        "employees",
        "sector",
        "message",
        "consent_contact",
        "consent_marketing",
    ]


class PartnerInquiryForm(AntiSpamMixin):
    firm_name = forms.CharField(
        label="Nombre del despacho",
        max_length=150,
        error_messages={"required": "Escribe el nombre del despacho."},
        widget=forms.TextInput(attrs={"autocomplete": "organization"}),
    )
    contact_name = forms.CharField(
        label="Persona de contacto",
        max_length=150,
        error_messages={"required": "Escribe tu nombre."},
        widget=forms.TextInput(attrs={"autocomplete": "name"}),
    )
    email = forms.EmailField(
        label="Correo",
        max_length=254,
        error_messages={
            "required": "Escribe tu correo.",
            "invalid": "Escribe un correo con el formato nombre@despacho.es.",
        },
        widget=forms.EmailInput(attrs={"autocomplete": "email"}),
    )
    phone = forms.RegexField(
        label="Teléfono (opcional)",
        regex=r"^[0-9 +().-]{6,30}$",
        max_length=30,
        required=False,
        error_messages={"invalid": "Escribe solo números, espacios y el prefijo (+34)."},
        widget=forms.TextInput(attrs={"autocomplete": "tel", "inputmode": "tel"}),
    )
    num_clients = forms.ChoiceField(
        label="Nº aproximado de clientes",
        choices=[("", "Elige una opción"), *NUM_CLIENTS_CHOICES],
        error_messages={"required": "Elige cuántos clientes tiene el despacho, aproximadamente."},
    )
    message = forms.CharField(
        label="Mensaje (opcional)",
        max_length=3000,
        required=False,
        widget=forms.Textarea(attrs={"rows": 5}),
    )
    consent_contact = forms.BooleanField(
        label=consents.CONTACT_REQUEST,
        error_messages={"required": "Marca esta casilla para que podamos responderte."},
    )

    def clean_email(self):
        return clean_email_value(self.cleaned_data["email"])
