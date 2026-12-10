"""PROD-02: vistas del panel institucional, invitaciones y vínculo del estudiante."""

from __future__ import annotations

from django.conf import settings
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core import signing
from django.db import IntegrityError, transaction
from django.http import Http404, HttpResponse, HttpResponseNotAllowed
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST

from . import jobs
from .forms import CohortForm, InvitationAcceptForm, InvitationBatchForm
from .institutions import (
    InvitationError,
    accept_invitation,
    cohort_report,
    find_invitation,
    issue_invitations,
    report_csv,
    report_link_max_age,
    report_link_salt,
    role_in,
)
from .models import AuditEvent, Cohort, ConsentRecord, Enrollment, Job, Organization, Process
from .security import read_link, sign_link
from .views import mfa_required


def _organization_for(request, slug, roles=("admin", "orientador")):
    """Devuelve (organización, rol) o 404: nunca confirma la existencia de otro tenant."""
    organization = get_object_or_404(Organization, slug=slug, active=True)
    role = role_in(request.user, organization)
    if role not in roles:
        raise Http404()
    return organization, role


def invitation_accept(request, token):
    if request.method not in ("GET", "POST"):
        return HttpResponseNotAllowed(["GET", "POST"])
    invitation = find_invitation(token)
    if invitation is None:
        return render(request, "orienta/invitation_invalid.html", status=410)
    is_student = invitation.role == "estudiante"
    needs_account = not request.user.is_authenticated
    form = InvitationAcceptForm(
        request.POST if request.method == "POST" else None,
        needs_account=needs_account,
        is_student=is_student,
        guardian_authorization=invitation.guardian_authorization,
    )
    if request.method == "POST" and form.is_valid():
        try:
            with transaction.atomic():
                user = request.user
                if needs_account:
                    user = User.objects.create_user(
                        username=form.cleaned_data["alias"],
                        password=form.cleaned_data["password"],
                    )
                    if is_student:
                        Process.objects.create(owner=user)
                    band = form.cleaned_data["age_band"]
                    ConsentRecord.objects.create(
                        user=user,
                        notice_version=settings.ORIENTA_PRIVACY_NOTICE_VERSION,
                        age_band=band,
                        basis="representante" if band == "<14" else "titular",
                    )
                accept_invitation(
                    token, user, share_progress=form.cleaned_data.get("share_progress", False)
                )
        except IntegrityError:
            form.add_error("alias", "Ese alias no está disponible.")
        except InvitationError as error:
            return render(
                request,
                "orienta/invitation_invalid.html",
                {"notice": str(error)},
                status=409,
            )
        else:
            if needs_account:
                login(request, user)
            AuditEvent.objects.create(kind=f"invitation_accepted_{invitation.role}")
            if is_student:
                return redirect("dashboard")
            return redirect("institution_panel", slug=invitation.organization.slug)
    return render(
        request,
        "orienta/invitation_accept.html",
        {"form": form, "invitation": invitation, "is_student": is_student},
        status=400 if request.method == "POST" else 200,
    )


@login_required
@mfa_required
def institution_panel(request, slug):
    organization, role = _organization_for(request, slug)
    if request.method not in ("GET", "POST"):
        return HttpResponseNotAllowed(["GET", "POST"])
    form = CohortForm(request.POST if request.method == "POST" else None)
    if request.method == "POST":
        if role != "admin":
            raise Http404()
        if form.is_valid():
            Cohort.objects.get_or_create(organization=organization, **form.cleaned_data)
            AuditEvent.objects.create(kind="cohort_created")
            return redirect("institution_panel", slug=slug)
    cohorts = [
        {"cohort": cohort, "enrolled": cohort.enrollments.count()}
        for cohort in organization.cohorts.all()
    ]
    pending = organization.invitations.filter(used_at__isnull=True, expires_at__gt=timezone.now())
    return render(
        request,
        "orienta/institution_panel.html",
        {
            "organization": organization,
            "role": role,
            "cohorts": cohorts,
            "form": form,
            "seats_used": organization.seats_used(),
            "pending_invitations": pending.count(),
            "staff_form": InvitationBatchForm(prefix="staff", allow_guardian=False),
        },
        status=400 if request.method == "POST" else 200,
    )


@login_required
@mfa_required
def cohort_detail(request, slug, cohort_id):
    organization, role = _organization_for(request, slug)
    cohort = get_object_or_404(Cohort, pk=cohort_id, organization=organization)
    reports = Job.objects.filter(
        kind="institution_report",
        payload__organization_id=organization.pk,
        payload__cohort_id=cohort.pk,
    ).order_by("-created_at")[:5]
    links = []
    for job in reports:
        token = sign_link({"job": job.pk, "org": organization.pk}, salt=report_link_salt())
        links.append({"job": job, "token": token})
    return render(
        request,
        "orienta/cohort_detail.html",
        {
            "organization": organization,
            "role": role,
            "cohort": cohort,
            "report": cohort_report(cohort),
            "invite_form": InvitationBatchForm(),
            "reports": links,
        },
    )


@login_required
@mfa_required
@require_POST
def cohort_invitations(request, slug, cohort_id):
    organization, _role = _organization_for(request, slug)
    cohort = get_object_or_404(Cohort, pk=cohort_id, organization=organization)
    form = InvitationBatchForm(request.POST)
    if not form.is_valid():
        return redirect("cohort_detail", slug=slug, cohort_id=cohort.pk)
    tokens = issue_invitations(
        organization,
        "estudiante",
        count=form.cleaned_data["count"],
        cohort=cohort,
        days=form.cleaned_data["days"],
        guardian_authorization=form.cleaned_data["guardian_authorization"],
        created_by=request.user,
    )
    AuditEvent.objects.create(kind="student_invitations_issued")
    return render(
        request,
        "orienta/invitation_tokens.html",
        {
            "organization": organization,
            "cohort": cohort,
            "links": [request.build_absolute_uri(f"/invitacion/{t}/") for t in tokens],
            "days": form.cleaned_data["days"],
        },
    )


@login_required
@mfa_required
@require_POST
def staff_invitation(request, slug):
    organization, _role = _organization_for(request, slug, roles=("admin",))
    form = InvitationBatchForm(request.POST, prefix="staff", allow_guardian=False)
    role = request.POST.get("staff-role", "orientador")
    if not form.is_valid() or role not in ("orientador", "admin"):
        return redirect("institution_panel", slug=slug)
    tokens = issue_invitations(
        organization,
        role,
        count=form.cleaned_data["count"],
        days=form.cleaned_data["days"],
        created_by=request.user,
    )
    AuditEvent.objects.create(kind="staff_invitations_issued")
    return render(
        request,
        "orienta/invitation_tokens.html",
        {
            "organization": organization,
            "links": [request.build_absolute_uri(f"/invitacion/{t}/") for t in tokens],
            "days": form.cleaned_data["days"],
            "staff_role": role,
        },
    )


@login_required
@mfa_required
@require_POST
def request_report(request, slug, cohort_id):
    organization, _role = _organization_for(request, slug)
    cohort = get_object_or_404(Cohort, pk=cohort_id, organization=organization)
    # Un reporte por curso y hora: pedirlo de nuevo devuelve el mismo trabajo.
    hour = timezone.now().strftime("%Y%m%d%H")
    jobs.submit(
        "institution_report",
        {"organization_id": organization.pk, "cohort_id": cohort.pk, "hour": hour},
    )
    AuditEvent.objects.create(kind="institution_report_requested")
    return redirect("cohort_detail", slug=slug, cohort_id=cohort.pk)


@login_required
@mfa_required
@require_GET
def download_report(request, slug, job_id):
    organization, _role = _organization_for(request, slug)
    try:
        data = read_link(
            request.GET.get("firma", ""), max_age=report_link_max_age(), salt=report_link_salt()
        )
    except signing.BadSignature:
        raise Http404()
    if data.get("job") != job_id or data.get("org") != organization.pk:
        raise Http404()
    job = get_object_or_404(
        Job,
        pk=job_id,
        kind="institution_report",
        status="done",
        payload__organization_id=organization.pk,
    )
    response = HttpResponse(report_csv(job.result), content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = f'attachment; filename="orienta-reporte-{job.pk}.csv"'
    AuditEvent.objects.create(kind="institution_report_downloaded")
    return response


@login_required
@require_POST
def share_progress(request):
    enrollment = get_object_or_404(Enrollment, user=request.user)
    enrollment.share_progress = request.POST.get("share") == "si"
    enrollment.share_changed_at = timezone.now()
    enrollment.save(update_fields=["share_progress", "share_changed_at"])
    AuditEvent.objects.create(kind="share_progress_changed")
    return redirect("dashboard")
