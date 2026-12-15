from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.cache import patch_cache_control
from django.views.decorators.http import require_GET, require_POST

from apps.core.examples import area_rows
from apps.leads import consents
from apps.leads.antispam import is_spam, make_token
from apps.leads.emails import calendly_url
from apps.leads.forms import ResultLeadForm
from apps.leads.models import Lead, Partner
from apps.leads.ratelimit import is_limited
from apps.leads.services import create_lead
from scoring.engine import InvalidAnswers
from scoring.questions import get_questionnaire

from .forms import ScoreForm
from .models import ScoreSubmission
from .services import LEVEL_MESSAGES, create_submission, exposures_with_area


def too_many(request):
    return render(request, "429.html", status=429)


def _recommending_partner(request):
    partner = request.attribution.partner
    if partner and partner.status == Partner.Status.PILOTO_ACTIVO:
        return partner
    return None


@require_GET
def intro(request):
    return render(
        request,
        "score/intro.html",
        {"partner": _recommending_partner(request), "areas": get_questionnaire().areas},
    )


@require_GET
def questions(request):
    form = ScoreForm(
        questionnaire=get_questionnaire(),
        initial={"ts": make_token(), **request.attribution.params},
    )
    return render(
        request,
        "score/questions.html",
        {"form": form, "partner": _recommending_partner(request)},
    )


@require_POST
def submit(request):
    if is_limited(request, "score"):
        return too_many(request)
    if is_spam(request.POST):
        return redirect("score:intro")
    questionnaire = get_questionnaire()
    form = ScoreForm(request.POST, questionnaire=questionnaire)
    if form.is_valid():
        try:
            submission = create_submission(
                questionnaire, form.answers(), form.profile(), request.attribution
            )
        except InvalidAnswers:
            pass
        else:
            response = redirect(submission)
            response.status_code = 303
            return response
    return render(
        request,
        "score/questions.html",
        {"form": form, "partner": _recommending_partner(request)},
        status=400,
    )


def _result_response(request, submission, lead_form, sent=False, status=200):
    questionnaire = get_questionnaire(submission.questionnaire_version)
    context = {
        "submission": submission,
        "level_message": LEVEL_MESSAGES[submission.level],
        "exposures": exposures_with_area(submission),
        "rows": area_rows(questionnaire, submission.area_scores),
        "calendly_url": calendly_url(submission.level),
        "lead_form": lead_form,
        "sent": sent,
        "consent_contact_text": consents.CONTACT_RESULT,
    }
    response = render(request, "score/result.html", context, status=status)
    patch_cache_control(response, private=True, no_store=True, max_age=0)
    response["X-Robots-Tag"] = "noindex, nofollow"
    return response


@require_GET
def result(request, pk):
    submission = get_object_or_404(ScoreSubmission, pk=pk)
    form = ResultLeadForm(initial={"ts": make_token()})
    return _result_response(request, submission, form, sent=request.GET.get("enviado") == "1")


@require_POST
def lead(request, pk):
    submission = get_object_or_404(ScoreSubmission, pk=pk)
    if is_limited(request, "form"):
        return too_many(request)
    done_url = reverse("score:result", args=[pk]) + "?enviado=1#recibir"
    if is_spam(request.POST):
        return redirect(done_url)
    form = ResultLeadForm(request.POST)
    if not form.is_valid():
        return _result_response(request, submission, form, status=400)
    create_lead(
        request,
        form.cleaned_data,
        source=Lead.Source.SCORE,
        score=submission,
        contact_text=consents.CONTACT_RESULT,
    )
    response = redirect(done_url)
    response.status_code = 303
    return response
