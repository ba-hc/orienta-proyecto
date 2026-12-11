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
from django.urls import reverse
from django.views.decorators.http import require_GET, require_POST
from .domain import (
    compare,
    decrypt_response,
    decrypt_riasec_response,
    encrypt_response,
    finalize_riasec_attempt,
    save_riasec_progress,
    summarize,
)
from .forms import AccountForm, InterestForm, PairForm, PriorityForm, RiasecInterestForm
from .models import (
    AuditEvent,
    Comparison,
    ConsentRecord,
    InterestResponse,
    Offer,
    Priority,
    Process,
    RiasecResult,
    SavedOffer,
)
from .report_pdf import render_process_pdf
from .riasec import (
    DIMENSION_LABELS,
    EXPECTED_ITEMS,
    INSTRUMENT_VERSION as RIASEC_INSTRUMENT_VERSION,
    ITEM_DIMENSIONS,
    SCORING_VERSION as RIASEC_SCORING_VERSION,
    RiasecValidationError,
    load_official_items,
    score_mini_ip,
)

logger = logging.getLogger("orienta")


def mfa_required(view):
    """Exige segundo factor verificado en la sesión a cuentas con privilegios."""
    from functools import wraps

    from .security import MFA_SESSION_KEY, requires_mfa

    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if requires_mfa(request.user) and not request.session.get(MFA_SESSION_KEY):
            return redirect(f"{reverse('mfa_verify')}?next={request.path}")
        return view(request, *args, **kwargs)

    return wrapper


def _account_error(request, form, mode, notice, status):
    return render(
        request,
        "orienta/account.html",
        {"form": form, "mode": mode, "notice": notice, "privacy_version": _privacy_version()},
        status=status,
    )


def _privacy_version():
    from django.conf import settings

    return settings.ORIENTA_PRIVACY_NOTICE_VERSION


def account(request):
    from .security import clear_failures, is_throttled, register_failure

    if request.user.is_authenticated:
        return redirect("dashboard")
    if request.method not in ("GET", "POST"):
        return HttpResponseNotAllowed(["GET", "POST"])
    form = AccountForm(request.POST if request.method == "POST" else None)
    attempts = request.session.get("login_attempts", 0)
    if request.method == "POST":
        mode = request.POST.get("mode", "login")
        alias_raw = request.POST.get("alias", "")[:32]
        # Doble barrera: contador de la sesión y contador persistente por IP y alias
        # (seudonimizados por HMAC, compartido entre procesos del servidor).
        if attempts >= 10 or is_throttled(request, alias_raw):
            return _account_error(
                request,
                form,
                mode,
                "Demasiados intentos. Espera 15 minutos antes de volver a intentarlo.",
                429,
            )
        if form.is_valid():
            alias = form.cleaned_data["alias"]
            password = form.cleaned_data["password"]
            if mode == "create":
                try:
                    with transaction.atomic():
                        user = User.objects.create_user(username=alias, password=password)
                        Process.objects.create(owner=user)
                        ConsentRecord.objects.create(
                            user=user,
                            notice_version=_privacy_version(),
                            age_band=form.cleaned_data["age_band"],
                            basis="titular",
                        )
                except IntegrityError:
                    request.session["login_attempts"] = attempts + 1
                    register_failure(request, alias)
                    return _account_error(
                        request, form, mode, "No fue posible crear el proceso con ese alias.", 400
                    )
                login(request, user)
                request.session.pop("login_attempts", None)
                AuditEvent.objects.create(kind="process_created")
                return redirect("dashboard")
            user = authenticate(request, username=alias, password=password)
            if user is not None:
                login(request, user)
                request.session.pop("login_attempts", None)
                clear_failures(request, alias)
                AuditEvent.objects.create(kind="process_resumed")
                return redirect("dashboard")
            request.session["login_attempts"] = attempts + 1
            register_failure(request, alias)
            return _account_error(request, form, mode, "Alias o contraseña incorrectos.", 400)
        request.session["login_attempts"] = attempts + 1
        register_failure(request, alias_raw)
    return render(
        request,
        "orienta/account.html",
        {
            "form": form,
            "mode": request.POST.get("mode", "login") if request.method == "POST" else "login",
            "privacy_version": _privacy_version(),
        },
        status=400 if request.method == "POST" else 200,
    )


def own_process(request, process_id=None):
    if not request.user.is_authenticated:
        return None
    if process_id is not None:
        return get_object_or_404(Process, pk=process_id, owner=request.user)
    process, _ = Process.objects.get_or_create(owner=request.user)
    return process


@login_required
def dashboard(request):
    from .models import Enrollment, Membership

    membership = Membership.objects.filter(user=request.user).select_related("organization")
    membership = membership.first()
    if membership and not Enrollment.objects.filter(user=request.user).exists():
        return redirect("institution_panel", slug=membership.organization.slug)
    process = own_process(request)
    is_legacy = process.instrument_version == "ORIENTA-EXPLORA-1" and process.responses.exists()
    return render(
        request,
        "orienta/dashboard.html",
        {
            "process": process,
            "is_legacy": is_legacy,
            "answered": process.responses.count(),
            "expected_total": 12 if is_legacy else len(EXPECTED_ITEMS),
            "priority_count": process.priorities.count(),
            "saved_count": process.saved.count(),
            "comparison": Comparison.objects.filter(process=process).first(),
            "has_riasec": RiasecResult.objects.filter(process=process).exists(),
            "enrollment": Enrollment.objects.filter(user=request.user)
            .select_related("cohort__organization")
            .first(),
        },
    )


def _build_riasec_profile_context(process: Process, values: dict[int, int]):
    result_obj = RiasecResult.objects.filter(process=process).first()
    if len(values) != len(EXPECTED_ITEMS):
        return False, None, result_obj
    scored = score_mini_ip(
        values,
        instrument_version=RIASEC_INSTRUMENT_VERSION,
        scoring_version=RIASEC_SCORING_VERSION,
    )
    ties_tuple = (
        tuple(tuple(group) for group in result_obj.ties if group)
        if result_obj and result_obj.ties
        else scored.ties
    )
    profile = {
        "instrument_version": result_obj.instrument_version
        if result_obj
        else scored.instrument_version,
        "scoring_version": result_obj.scoring_version if result_obj else scored.scoring_version,
        "scores": scored.scores,
        "ordered_scales": [
            {"dimension": dim, "label": DIMENSION_LABELS[dim], "score": score}
            for dim, score in scored.ordered_scales
        ],
        "ties": [[f"{DIMENSION_LABELS.get(d, d)} ({d})" for d in group] for group in ties_tuple],
    }
    return True, profile, result_obj


@login_required
def interests(request):
    process = own_process(request)
    if request.method not in ("GET", "POST"):
        return HttpResponseNotAllowed(["GET", "POST"])

    is_legacy = process.instrument_version == "ORIENTA-EXPLORA-1" and process.responses.exists()
    if is_legacy:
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
            {
                "form": form,
                "summary": summary,
                "process": process,
                "is_riasec": False,
                "instrument_version": process.instrument_version,
                "scoring_version": process.scoring_version,
                "answered_count": len(values),
                "expected_total": 12,
                "missing_count": max(0, 12 - len(values)),
                "missing_items": [],
                "riasec_complete": False,
                "riasec_profile": None,
            },
            status=400 if request.method == "POST" and form.errors else 200,
        )

    try:
        official_items = load_official_items()
        responses_qs = list(process.responses.all())
        values = (
            {r.item: decrypt_riasec_response(r, process.instrument_version) for r in responses_qs}
            if responses_qs
            else {}
        )
    except (InvalidTag, ValueError, RiasecValidationError, RuntimeError):
        logger.error("interest_integrity_failed")
        return render(
            request,
            "orienta/error.html",
            {
                "notice": "No se pudo verificar la integridad de tus respuestas. No se mostrará un resultado. Contacta al responsable de la demo."
            },
            status=503,
        )

    action = request.POST.get("action", "complete") if request.method == "POST" else "complete"
    allow_partial = request.method == "POST" and action == "save_partial"
    form = RiasecInterestForm(
        request.POST if request.method == "POST" else None,
        items=official_items,
        allow_partial=allow_partial,
        initial={f"item_{k}": v for k, v in values.items()},
    )

    if request.method == "POST" and form.is_valid():
        if allow_partial:
            partial_map = {
                item_id: form.cleaned_data[f"item_{item_id}"]
                for item_id in sorted(EXPECTED_ITEMS)
                if form.cleaned_data.get(f"item_{item_id}") is not None
            }
            try:
                with transaction.atomic():
                    total = save_riasec_progress(process, partial_map)
                    # Si ya había perfil, editar y guardar «parcial» también lo recalcula.
                    if (
                        total == len(EXPECTED_ITEMS)
                        and RiasecResult.objects.filter(process=process).exists()
                    ):
                        finalize_riasec_attempt(process)
            except RiasecValidationError:
                return render(
                    request,
                    "orienta/error.html",
                    {"notice": "No se pudieron guardar las respuestas parciales."},
                    status=400,
                )
            AuditEvent.objects.create(kind="interests_partial_saved")
            return redirect("interests")

        complete_map = {
            item_id: form.cleaned_data[f"item_{item_id}"] for item_id in sorted(EXPECTED_ITEMS)
        }
        try:
            # Guardar y puntuar en una sola transacción: o cambian ambos o ninguno.
            with transaction.atomic():
                save_riasec_progress(process, complete_map)
                finalize_riasec_attempt(process)
        except RiasecValidationError:
            return render(
                request,
                "orienta/error.html",
                {"notice": "Completa los 30 ítems válidos para generar el perfil RIASEC."},
                status=400,
            )
        AuditEvent.objects.create(kind="interests_completed")
        return redirect("interests")

    missing_ids = sorted(EXPECTED_ITEMS - set(values.keys()))
    missing_items = [
        {
            "id": item_id,
            "dimension": ITEM_DIMENSIONS[item_id],
            "dimension_label": DIMENSION_LABELS[ITEM_DIMENSIONS[item_id]],
        }
        for item_id in missing_ids
    ]

    riasec_complete, riasec_profile, _result_obj = _build_riasec_profile_context(process, values)
    return render(
        request,
        "orienta/interests.html",
        {
            "form": form,
            "summary": [],
            "process": process,
            "is_riasec": True,
            "instrument_version": RIASEC_INSTRUMENT_VERSION,
            "scoring_version": RIASEC_SCORING_VERSION,
            "answered_count": len(values),
            "expected_total": len(EXPECTED_ITEMS),
            "missing_count": len(missing_ids),
            "missing_items": missing_items,
            "riasec_complete": riasec_complete,
            "riasec_profile": riasec_profile,
        },
        status=400 if request.method == "POST" and form.errors else 200,
    )


@login_required
def priorities(request):
    process = own_process(request)
    if request.method not in ("GET", "POST"):
        return HttpResponseNotAllowed(["GET", "POST"])
    existing = dict(process.priorities.values_list("dimension", "level"))
    form = PriorityForm(request.POST if request.method == "POST" else None, initial=existing)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            for key, value in form.cleaned_data.items():
                if value is None:
                    Priority.objects.filter(process=process, dimension=key).delete()
                else:
                    Priority.objects.update_or_create(
                        process=process, dimension=key, defaults={"level": value}
                    )
            process.save(update_fields=["updated_at"])
        AuditEvent.objects.create(kind="priorities_saved")
        return redirect("priorities")
    return render(
        request,
        "orienta/priorities.html",
        {"form": form, "saved": existing},
        status=400 if request.method == "POST" and form.errors else 200,
    )


@login_required
def catalog(request):
    from .models import Campus

    process = own_process(request)
    q = request.GET.get("q", "")[:120].strip()
    campus = request.GET.get("campus", "")[:70].strip()
    offers = Offer.objects.filter(active=True).select_related("career", "campus", "source")
    if q:
        offers = offers.filter(
            Q(code__icontains=q) | Q(career__name__icontains=q) | Q(campus__name__icontains=q)
        )
    if campus:
        offers = offers.filter(campus__name=campus)
    offers = list(offers)
    return render(
        request,
        "orienta/catalog.html",
        {
            "offers": offers,
            "query": q,
            "count": len(offers),
            "campuses": Campus.objects.order_by("name"),
            "selected_campus": campus,
            "saved": set(process.saved.values_list("offer_id", flat=True)),
        },
    )


@login_required
def detail(request, offer_id):
    process = own_process(request)
    offer = get_object_or_404(
        Offer.objects.select_related("career", "campus", "source").prefetch_related("data__source"),
        pk=offer_id,
        active=True,
    )
    return render(
        request,
        "orienta/detail.html",
        {
            "offer": offer,
            "data": offer.data.all(),
            "saved": process.saved.filter(offer=offer).exists(),
        },
    )


@login_required
@require_POST
def save_offer(request, offer_id):
    process = own_process(request)
    offer = get_object_or_404(Offer, pk=offer_id, active=True)
    SavedOffer.objects.get_or_create(process=process, offer=offer)
    AuditEvent.objects.create(kind="offer_saved")
    return redirect(request.POST.get("next") or "catalog")


@login_required
@require_POST
def remove_offer(request, offer_id):
    process = own_process(request)
    SavedOffer.objects.filter(process=process, offer_id=offer_id).delete()
    AuditEvent.objects.create(kind="offer_removed")
    return redirect(request.POST.get("next") or "saved")


@login_required
def saved(request):
    process = own_process(request)
    entries = process.saved.select_related(
        "offer__career", "offer__campus", "offer__source"
    ).order_by("offer__career__name", "offer__campus__name")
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
    priorities = dict(process.priorities.values_list("dimension", "level"))
    rows = compare(current.offer_a, current.offer_b, priorities) if current else []
    return render(
        request,
        "orienta/comparison.html",
        {
            "form": form,
            "comparison": current,
            "rows": rows,
            "location_priority": priorities.get("ubicacion"),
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
        from .security import record_tombstone

        user = request.user
        with transaction.atomic():
            record_tombstone(user)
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


@login_required
@require_GET
def process_report_pdf(request, process_id):
    process = own_process(request, process_id)
    answered_ids = set(process.responses.values_list("item", flat=True))
    pdf_bytes = render_process_pdf(process, answered_items=answered_ids)
    response = HttpResponse(pdf_bytes, content_type="application/pdf")
    response["Content-Disposition"] = f'inline; filename="orienta-informe-{process.pk}.pdf"'
    return response


@require_POST
def end_session(request):
    logout(request)
    return redirect("account")


@require_GET
def health(request):
    from django.conf import settings
    from django.db import connection

    with connection.cursor() as cursor:
        cursor.execute("SELECT 1")
        cursor.fetchone()
    return JsonResponse({"status": "ok", "env": settings.DJANGO_ENV})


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
@mfa_required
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
@mfa_required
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
    """PROD-03: sugerencias desde el RiasecResult persistido del estudiante.

    El puntaje es solo la afinidad de Pearson entre perfiles RIASEC; no lee prioridades
    académicas ni respuestas individuales, y no ordena carreras con un ganador. La entrada
    manual de un perfil queda solo para personal (verificación de mappings), porque un perfil
    de otro instrumento no es comparable y el estudiante ya tiene el suyo.
    """
    from .occupations import build_suggestions

    process = own_process(request)
    manual = request.user.is_staff and request.GET.get("modo") == "manual"
    context = {
        "manual": manual,
        "can_manual": request.user.is_staff,
        "result": None,
        "error": None,
        "profile_state": None,
        "profile": None,
    }
    if manual:
        submitted = any(key in request.GET for key, _ in RIASEC_FIELDS)
        values = {key: request.GET.get(key, "").strip()[:20] for key, _ in RIASEC_FIELDS}
        context["fields"] = [(key, label, values[key]) for key, label in RIASEC_FIELDS]
        context["submitted"] = submitted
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

    result_obj = RiasecResult.objects.filter(process=process).first()
    if result_obj is None:
        legacy = process.instrument_version == "ORIENTA-EXPLORA-1" and process.responses.exists()
        context["profile_state"] = "legacy" if legacy else "incomplete"
    elif (result_obj.instrument_version, result_obj.scoring_version) != (
        RIASEC_INSTRUMENT_VERSION,
        RIASEC_SCORING_VERSION,
    ):
        context["profile_state"] = "unsupported"
    else:
        scores = result_obj.as_dict()
        context["profile_state"] = "complete"
        context["profile"] = {
            "instrument_version": result_obj.instrument_version,
            "scoring_version": result_obj.scoring_version,
            "computed_at": result_obj.computed_at,
            "scales": [
                {"dimension": key, "label": label, "score": scores[key]}
                for key, label in RIASEC_FIELDS
            ],
        }
        context["result"] = build_suggestions({key: float(v) for key, v in scores.items()})
    return render(request, "orienta/occupation_suggestions.html", context)


# --------------------------------------------------------------------------- ENG-02
@require_GET
def privacy_notice(request):
    from django.conf import settings

    return render(
        request,
        "orienta/privacy.html",
        {
            "version": settings.ORIENTA_PRIVACY_NOTICE_VERSION,
            "retention_days": settings.ORIENTA_RETENTION_DAYS,
        },
    )


@require_GET
def terms(request):
    return render(request, "orienta/terms.html")


@require_GET
def for_institutions(request):
    """BIZ-02: página pública honesta para establecimientos (sin afirmar validación)."""
    from django.conf import settings

    return render(
        request,
        "orienta/for_institutions.html",
        {"contact": getattr(settings, "ORIENTA_CONTACT_EMAIL", "")},
    )


@login_required
@require_GET
def export_my_data(request):
    """Derecho de acceso y portabilidad: todo lo que Orienta guarda de esta cuenta, legible."""
    from django.utils import timezone

    process = own_process(request)
    responses = []
    for response in process.responses.order_by("item"):
        try:
            if process.instrument_version == "ORIENTA-EXPLORA-1":
                value = decrypt_response(response)
            else:
                value = decrypt_riasec_response(response, process.instrument_version)
        except (InvalidTag, ValueError, RiasecValidationError):
            value = None
        responses.append({"item": response.item, "valor": value})
    result = RiasecResult.objects.filter(process=process).first()
    comparison_obj = Comparison.objects.filter(process=process).first()
    payload = {
        "generado": timezone.now().isoformat(),
        "cuenta": {
            "alias": request.user.username,
            "creada": request.user.date_joined.isoformat(),
            "ultimo_acceso": request.user.last_login.isoformat()
            if request.user.last_login
            else None,
        },
        "consentimientos": [
            {
                "aviso": c.notice_version,
                "tramo_edad": c.age_band,
                "base": c.basis,
                "aceptado": c.accepted_at.isoformat(),
                "revocado": c.revoked_at.isoformat() if c.revoked_at else None,
            }
            for c in request.user.consents.all()
        ],
        "proceso": {
            "id": str(process.pk),
            "instrumento": process.instrument_version,
            "scoring": process.scoring_version,
            "respuestas": responses,
            "perfil_riasec": result.as_dict() if result else None,
            "prioridades": dict(process.priorities.values_list("dimension", "level")),
            "guardados": list(process.saved.values_list("offer__code", flat=True)),
            "comparacion": [comparison_obj.offer_a.code, comparison_obj.offer_b.code]
            if comparison_obj
            else None,
        },
    }
    AuditEvent.objects.create(kind="data_exported")
    response = JsonResponse(payload, json_dumps_params={"ensure_ascii": False, "indent": 2})
    response["Content-Disposition"] = 'attachment; filename="orienta-mis-datos.json"'
    return response


def _safe_next(request, default="dashboard"):
    from django.utils.http import url_has_allowed_host_and_scheme

    target = request.POST.get("next") or request.GET.get("next") or ""
    if target and url_has_allowed_host_and_scheme(target, {request.get_host()}, True):
        return target
    return reverse(default)


@login_required
def mfa_setup(request):
    from .forms import TOTPForm
    from .models import TOTPDevice
    from .security import (
        MFA_SESSION_KEY,
        decrypt_secret,
        encrypt_secret,
        new_totp_secret,
        provisioning_uri,
        verify_totp,
    )

    if request.method not in ("GET", "POST"):
        return HttpResponseNotAllowed(["GET", "POST"])
    device = TOTPDevice.objects.filter(user=request.user).first()
    if device and device.confirmed:
        return redirect("mfa_verify")
    if device is None:
        secret = new_totp_secret()
        device = TOTPDevice.objects.create(
            user=request.user, encrypted_secret=encrypt_secret(request.user.pk, secret)
        )
    secret = decrypt_secret(request.user.pk, device.encrypted_secret)
    form = TOTPForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        counter = verify_totp(secret, form.cleaned_data["code"], device.last_counter)
        if counter is not None:
            device.confirmed, device.last_counter = True, counter
            device.save(update_fields=["confirmed", "last_counter"])
            request.session.cycle_key()
            request.session[MFA_SESSION_KEY] = True
            AuditEvent.objects.create(kind="mfa_enrolled")
            return redirect(_safe_next(request))
        form.add_error("code", "El código no coincide. Revisa la hora de tu dispositivo.")
    return render(
        request,
        "orienta/mfa_setup.html",
        {
            "form": form,
            "secret": " ".join(secret[i : i + 4] for i in range(0, len(secret), 4)),
            "uri": provisioning_uri(secret, request.user.username),
            "next": request.GET.get("next", ""),
        },
        status=400 if request.method == "POST" else 200,
    )


@login_required
def mfa_verify(request):
    from .forms import TOTPForm
    from .models import TOTPDevice
    from .security import (
        MFA_SESSION_KEY,
        clear_mfa_failures,
        decrypt_secret,
        mfa_locked,
        register_mfa_failure,
        verify_totp,
    )

    if request.method not in ("GET", "POST"):
        return HttpResponseNotAllowed(["GET", "POST"])
    device = TOTPDevice.objects.filter(user=request.user, confirmed=True).first()
    if device is None:
        target = reverse("mfa_setup")
        if request.GET.get("next"):
            target += f"?next={request.GET['next']}"
        return redirect(target)
    form = TOTPForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and mfa_locked(request.user.pk):
        AuditEvent.objects.create(kind="mfa_locked")
        return render(
            request,
            "orienta/mfa_verify.html",
            {
                "form": TOTPForm(),
                "next": request.GET.get("next", ""),
                "notice": "Demasiados códigos incorrectos. Espera 15 minutos o pide al responsable técnico que revise tu cuenta.",
            },
            status=429,
        )
    if request.method == "POST" and form.is_valid():
        secret = decrypt_secret(request.user.pk, device.encrypted_secret)
        counter = verify_totp(secret, form.cleaned_data["code"], device.last_counter)
        if counter is not None:
            device.last_counter = counter
            device.save(update_fields=["last_counter"])
            clear_mfa_failures(request.user.pk)
            request.session.cycle_key()
            request.session[MFA_SESSION_KEY] = True
            AuditEvent.objects.create(kind="mfa_verified")
            return redirect(_safe_next(request))
        register_mfa_failure(request.user.pk)
        AuditEvent.objects.create(kind="mfa_failed")
        form.add_error("code", "Código inválido o ya utilizado.")
    return render(
        request,
        "orienta/mfa_verify.html",
        {"form": form, "next": request.GET.get("next", "")},
        status=400 if request.method == "POST" else 200,
    )
