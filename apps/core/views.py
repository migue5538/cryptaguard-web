from django.conf import settings
from django.http import Http404
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods

from apps.leads import consents
from apps.leads.antispam import is_spam, make_token
from apps.leads.forms import ContactForm, PartnerInquiryForm
from apps.leads.models import Lead
from apps.leads.ratelimit import is_limited
from apps.leads.services import create_inquiry, create_lead
from scoring.questions import get_questionnaire

from . import content
from .examples import area_rows, example_result, sample_question


def home(request):
    return render(
        request,
        "core/home.html",
        {
            "example": example_result(),
            "sample": sample_question(),
            "areas": get_questionnaire().areas,
            "organization": content.organization(),
        },
    )


def page(template, extra=None):
    def view(request):
        return render(request, template, extra() if extra else {})

    return view


def services_context():
    return {"faq": content.FAQ, "services_ld": content.services_ld(), "faq_ld": content.faq_ld()}


def _form_view(request, form_class, template, on_valid, done_anchor):
    done_url = request.path + "?enviado=1#" + done_anchor
    if request.method == "POST":
        if is_limited(request, "form"):
            return render(request, "429.html", status=429)
        if is_spam(request.POST):
            return redirect(done_url)
        form = form_class(request.POST)
        if form.is_valid():
            on_valid(form.cleaned_data)
            response = redirect(done_url)
            response.status_code = 303
            return response
        status = 400
    else:
        form = form_class(initial={"ts": make_token()})
        status = 200
    context = {"form": form, "sent": request.GET.get("enviado") == "1"}
    return render(request, template, context, status=status)


@require_http_methods(["GET", "POST"])
def contact(request):
    def on_valid(data):
        create_lead(
            request,
            data,
            source=Lead.Source.CONTACTO,
            partner=request.attribution.partner,
            contact_text=consents.CONTACT_REQUEST,
        )

    return _form_view(request, ContactForm, "core/contact.html", on_valid, "formulario")


@require_http_methods(["GET", "POST"])
def partners(request):
    return _form_view(
        request,
        PartnerInquiryForm,
        "core/partners.html",
        lambda data: create_inquiry(request, data),
        "solicitar",
    )


def style_guide(request):
    if not settings.DEBUG:
        raise Http404
    example = example_result()
    q = get_questionnaire()
    return render(
        request,
        "core/style_guide.html",
        {"example": example, "rows": area_rows(q, example.area_scores)},
    )
