import logging
from cryptography.exceptions import InvalidTag
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db import IntegrityError, transaction
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import HttpResponse, HttpResponseNotAllowed, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_GET, require_POST
from .domain import compare, decrypt_response, encrypt_response, summarize
from .forms import AccountForm, InterestForm, PairForm, PriorityForm
from .models import (
    AuditEvent,
    Campus,
    Comparison,
    InterestResponse,
    Offer,
    Priority,
    Process,
    SavedOffer,
)

logger = logging.getLogger("orienta")


def account(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    if request.method not in ("GET", "POST"):
        return HttpResponseNotAllowed(["GET", "POST"])
    form = AccountForm(request.POST if request.method == "POST" else None)
    attempts = request.session.get("login_attempts", 0)
    if request.method == "POST":
        if attempts >= 10:
            return render(
                request,
                "orienta/account.html",
                {
                    "form": form,
                    "notice": "Demasiados intentos en esta sesión. Cierra el navegador y vuelve a intentarlo en el entorno local.",
                },
                status=429,
            )
        if form.is_valid():
            alias, password = form.cleaned_data["alias"], form.cleaned_data["password"]
            mode = request.POST.get("mode")
            if mode == "create":
                try:
                    with transaction.atomic():
                        user = User.objects.create_user(username=alias, password=password)
                        Process.objects.create(owner=user)
                except IntegrityError:
                    form.add_error(
                        "alias", "Este alias ya está ocupado. Elige otro o retoma tu proceso."
                    )
                else:
                    login(request, user)
                    AuditEvent.objects.create(kind="account_created")
                    return redirect("dashboard")
            elif mode == "login":
                user = authenticate(request, username=alias, password=password)
                if user:
                    login(request, user)
                    request.session["login_attempts"] = 0
                    AuditEvent.objects.create(kind="session_started")
                    return redirect("dashboard")
                request.session["login_attempts"] = attempts + 1
                form.add_error(None, "Alias o contraseña incorrectos. Revisa ambos datos.")
            else:
                return HttpResponse("Operación inválida", status=400)
    return render(request, "orienta/account.html", {"form": form})


def own_process(request, process_id=None):
    filters = {"owner": request.user}
    if process_id is not None:
        filters["pk"] = process_id
    return get_object_or_404(Process, **filters)


@login_required
@require_GET
def dashboard(request):
    process = own_process(request)
    return render(
        request,
        "orienta/dashboard.html",
        {
            "process": process,
            "answered": process.responses.count(),
            "priority_count": process.priorities.count(),
            "saved_count": process.saved.count(),
            "comparison": Comparison.objects.filter(process=process).first(),
        },
    )


@login_required
def interests(request):
    process = own_process(request)
    if request.method not in ("GET", "POST"):
        return HttpResponseNotAllowed(["GET", "POST"])
    try:
        values = {r.item: decrypt_response(r) for r in process.responses.all()}
    except (InvalidTag, ValueError):
        logger.error("interest_integrity_failed")
        return render(
            request,
            "orienta/error.html",
            {
                "notice": "No se pudo verificar la integridad de tus respuestas. No se mostrará un resultado. Contacta al responsable de la demo."
            },
            status=503,
        )
    form = InterestForm(
        request.POST if request.method == "POST" else None,
        initial={f"q{k}": v for k, v in values.items()},
    )
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            for i in range(1, 13):
                InterestResponse.objects.update_or_create(
                    process=process,
                    item=i,
                    defaults={
                        "encrypted_value": encrypt_response(
                            process.pk, i, form.cleaned_data[f"q{i}"]
                        )
                    },
                )
            process.save(update_fields=["updated_at"])
        AuditEvent.objects.create(kind="interests_saved")
        return redirect("interests")
    summary = summarize(values) if len(values) == 12 else []
    return render(
        request,
        "orienta/interests.html",
        {"form": form, "summary": summary, "process": process},
        status=400 if request.method == "POST" and form.errors else 200,
    )


@login_required
def priorities(request):
    process = own_process(request)
    if request.method not in ("GET", "POST"):
        return HttpResponseNotAllowed(["GET", "POST"])
    form = PriorityForm(
        request.POST if request.method == "POST" else None,
        initial=dict(process.priorities.values_list("dimension", "level")),
    )
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            for key, level in form.cleaned_data.items():
                if level is None:
                    Priority.objects.filter(process=process, dimension=key).delete()
                else:
                    Priority.objects.update_or_create(
                        process=process, dimension=key, defaults={"level": level}
                    )
            process.save(update_fields=["updated_at"])
        return redirect("dashboard")
    return render(
        request,
        "orienta/priorities.html",
        {"form": form},
        status=400 if request.method == "POST" and form.errors else 200,
    )


@login_required
@require_GET
def catalog(request):
    offers = Offer.objects.filter(active=True).select_related("career", "campus", "source")
    query = request.GET.get("q", "")[:120].strip()
    campus = request.GET.get("campus", "")[:70]
    if query:
        offers = offers.filter(Q(career__name__icontains=query) | Q(code__icontains=query))
    if campus:
        offers = offers.filter(campus__name=campus)
    saved = set(own_process(request).saved.values_list("offer_id", flat=True))
    return render(
        request,
        "orienta/catalog.html",
        {
            "offers": offers,
            "campuses": Campus.objects.all(),
            "query": query,
            "selected_campus": campus,
            "saved": saved,
            "count": offers.count(),
        },
    )


@login_required
@require_GET
def detail(request, offer_id):
    offer = get_object_or_404(
        Offer.objects.select_related("career", "campus", "source").prefetch_related("data__source"),
        pk=offer_id,
        active=True,
    )
    return render(
        request,
        "orienta/detail.html",
        {"offer": offer, "saved": own_process(request).saved.filter(offer=offer).exists()},
    )


@login_required
@require_POST
def save_offer(request, offer_id):
    offer = get_object_or_404(Offer, pk=offer_id, active=True)
    process = own_process(request)
    SavedOffer.objects.get_or_create(process=process, offer=offer)
    return redirect("saved")


@login_required
@require_POST
def remove_offer(request, offer_id):
    SavedOffer.objects.filter(process=own_process(request), offer_id=offer_id).delete()
    return redirect("saved")


@login_required
@require_GET
def saved(request):
    entries = own_process(request).saved.select_related("offer__career", "offer__campus").all()
    return render(request, "orienta/saved.html", {"entries": entries})


@login_required
def comparison(request):
    process = own_process(request)
    if request.method not in ("GET", "POST"):
        return HttpResponseNotAllowed(["GET", "POST"])
    current = (
        Comparison.objects.filter(process=process)
        .select_related(
            "offer_a__career",
            "offer_a__campus",
            "offer_a__source",
            "offer_b__career",
            "offer_b__campus",
            "offer_b__source",
        )
        .first()
    )
    initial = {"offer_a": current.offer_a_id, "offer_b": current.offer_b_id} if current else {}
    form = PairForm(request.POST if request.method == "POST" else None, initial=initial)
    if request.method == "POST" and form.is_valid():
        Comparison.objects.update_or_create(process=process, defaults=form.cleaned_data)
        AuditEvent.objects.create(kind="comparison_saved")
        return redirect("comparison")
    rows = (
        compare(
            current.offer_a,
            current.offer_b,
            dict(process.priorities.values_list("dimension", "level")),
        )
        if current
        else []
    )
    return render(
        request,
        "orienta/comparison.html",
        {
            "form": form,
            "comparison": current,
            "rows": rows,
            "location_priority": process.priorities.filter(dimension="ubicacion")
            .values_list("level", flat=True)
            .first(),
        },
        status=400 if request.method == "POST" and form.errors else 200,
    )


@login_required
def delete_process(request, process_id):
    process = own_process(request, process_id)
    if request.method not in ("GET", "POST"):
        return HttpResponseNotAllowed(["GET", "POST"])
    if request.method == "POST":
        if request.POST.get("confirm") != "ELIMINAR":
            return render(
                request,
                "orienta/delete.html",
                {"process": process, "notice": "Escribe ELIMINAR para confirmar la supresión."},
                status=400,
            )
        user = request.user
        with transaction.atomic():
            user.delete()
            AuditEvent.objects.create(kind="account_deleted")
        logout(request)
        return redirect("account")
    return render(request, "orienta/delete.html", {"process": process})


@login_required
@require_GET
def process_snapshot(request, process_id):
    process = own_process(request, process_id)
    return JsonResponse(
        {
            "id": str(process.pk),
            "instrument_version": process.instrument_version,
            "responses_count": process.responses.count(),
            "priorities": dict(process.priorities.values_list("dimension", "level")),
            "saved": list(process.saved.values_list("offer__code", flat=True)),
        }
    )


@require_POST
def end_session(request):
    logout(request)
    return redirect("account")


@require_GET
def health(request):
    from django.db import connection

    with connection.cursor() as cursor:
        cursor.execute("SELECT 1")
        cursor.fetchone()
    return JsonResponse({"status": "ok", "mode": "academic-local"})


@login_required
@require_GET
def occupation_catalog(request):
    from .models import Occupation, OccupationFamily, OccupationDatasetRelease

    current_release = OccupationDatasetRelease.objects.filter(
        provider="O*NET", is_current=True
    ).first()
    occupations = Occupation.objects.none()
    families = OccupationFamily.objects.none()
    query = request.GET.get("q", "")[:120].strip()
    family_id = request.GET.get("family", "")[:20]

    if current_release:
        occupations = Occupation.objects.filter(release=current_release).prefetch_related(
            "families"
        )
        families = OccupationFamily.objects.filter(release=current_release).order_by("title")
        if query:
            occupations = occupations.filter(
                Q(title__icontains=query)
                | Q(code__icontains=query)
                | Q(description__icontains=query)
            )
        if family_id.isdigit():
            occupations = occupations.filter(families__pk=int(family_id))
        occupations = occupations.distinct()

    paginator = Paginator(occupations.order_by("title", "pk"), 50)
    page_obj = paginator.get_page(request.GET.get("page"))
    return render(
        request,
        "orienta/occupation_catalog.html",
        {
            "release": current_release,
            "page_obj": page_obj,
            "total": paginator.count,
            "families": families,
            "query": query,
            "selected_family": family_id,
        },
    )


@login_required
@require_GET
def occupation_detail(request, occupation_id):
    from .models import Occupation, OccupationDatasetRelease, CareerOccupationMapping

    current_release = OccupationDatasetRelease.objects.filter(
        provider="O*NET", is_current=True
    ).first()
    occupation = get_object_or_404(
        Occupation.objects.filter(release=current_release).prefetch_related("families"),
        pk=occupation_id,
    )
    mappings = (
        CareerOccupationMapping.objects.filter(occupation=occupation, status="approved")
        .select_related("career")
        .prefetch_related("offer_links__offer__campus")
    )
    return render(
        request,
        "orienta/occupation_detail.html",
        {"occupation": occupation, "mappings": mappings},
    )


@login_required
@require_GET
def regional_coverage(request):
    from .occupations import regional_mapping_coverage

    return render(
        request,
        "orienta/regional_coverage.html",
        {"regions": regional_mapping_coverage()},
    )


@login_required
@require_GET
def mapping_review_queue(request):
    from .models import CareerOccupationMapping

    if not request.user.is_staff:
        return HttpResponse("No autorizado", status=403)
    pending = (
        CareerOccupationMapping.objects.filter(
            status="pending", occupation__release__is_current=True
        )
        .select_related("career", "occupation", "occupation__release", "created_by")
        .prefetch_related("reviews__reviewer")
    )
    return render(request, "orienta/mapping_review_queue.html", {"mappings": pending})


@login_required
@require_POST
def review_mapping(request, mapping_id):
    from django.core.exceptions import ObjectDoesNotExist
    from .occupations import record_mapping_review

    if not request.user.is_staff:
        return HttpResponse("No autorizado", status=403)
    try:
        record_mapping_review(
            mapping_id=mapping_id,
            reviewer=request.user,
            decision=request.POST.get("decision", ""),
            comment=request.POST.get("comment", ""),
        )
    except (ValueError, ObjectDoesNotExist) as error:
        return HttpResponse(str(error), status=400)
    return redirect("mapping_review_queue")


RIASEC_FIELDS = [
    ("R", "Realista"),
    ("I", "Investigador"),
    ("A", "Artístico"),
    ("S", "Social"),
    ("E", "Emprendedor"),
    ("C", "Convencional"),
]


@login_required
@require_GET
def occupation_suggestions(request):
    """Sugerencias por Pearson a partir de un perfil RIASEC ingresado explícitamente.

    No usa ORIENTA-EXPLORA-1 ni las prioridades académicas: esos datos no son RIASEC.
    """
    from .occupations import build_suggestions

    submitted = any(key in request.GET for key, _ in RIASEC_FIELDS)
    values = {key: request.GET.get(key, "").strip()[:20] for key, _ in RIASEC_FIELDS}
    context = {
        "fields": [(key, label, values[key]) for key, label in RIASEC_FIELDS],
        "submitted": submitted,
        "result": None,
        "error": None,
    }
    if submitted:
        profile, error = {}, None
        for key, _ in RIASEC_FIELDS:
            try:
                profile[key] = float(values[key].replace(",", "."))
            except ValueError:
                error = "Completa las seis dimensiones con valores numéricos."
                break
        if error is None:
            context["result"] = build_suggestions(profile)
        else:
            context["error"] = error
    return render(request, "orienta/occupation_suggestions.html", context)
