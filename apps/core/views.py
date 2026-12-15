from django.conf import settings
from django.http import Http404
from django.shortcuts import render

from scoring.questions import get_questionnaire

from .examples import area_rows, example_result


def home(request):
    return render(request, "core/home.html", {"example": example_result()})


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
