"""PROD-02: dos colegios sintéticos, cupos, invitaciones, roles, agregados k ≥ 10 y baja."""

import csv
import io
import re
from datetime import timedelta
from io import StringIO

from django.contrib.auth.models import User
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from orienta.domain import encrypt_riasec_response
from orienta.institutions import (
    InvitationError,
    accept_invitation,
    cohort_report,
    issue_invitations,
)
from orienta.models import (
    Cohort,
    ConsentRecord,
    Enrollment,
    InterestResponse,
    Invitation,
    Job,
    Membership,
    Organization,
    Priority,
    Process,
    RiasecResult,
)
from orienta.security import MFA_SESSION_KEY

PASSWORD = "Clave-institucional-77!"


def _student(alias, cohort, share=True, complete=True):
    user = User.objects.create_user(alias, password=PASSWORD)
    process = Process.objects.create(owner=user, instrument_version="ONET-MINI-IP-ES-V1")
    Enrollment.objects.create(user=user, cohort=cohort, share_progress=share)
    if complete:
        InterestResponse.objects.create(
            process=process,
            item=1,
            encrypted_value=encrypt_riasec_response(process.pk, 1, 4, "ONET-MINI-IP-ES-V1"),
        )
        RiasecResult.objects.create(
            process=process,
            instrument_version="ONET-MINI-IP-ES-V1",
            scoring_version="RIASEC-SUM-V1",
            idempotency_key=f"k-{alias}",
            score_r=20,
            score_i=1,
            score_a=1,
            score_s=1,
            score_e=1,
            score_c=1,
        )
        Priority.objects.create(process=process, dimension="arancel", level=3)
    return user


class InstitutionTestCase(TestCase):
    def setUp(self):
        self.alfa = Organization.objects.create(name="Colegio Alfa", slug="alfa", seats=30)
        self.beta = Organization.objects.create(name="Colegio Beta", slug="beta", seats=2)
        self.alfa_4a = Cohort.objects.create(organization=self.alfa, name="4°A", year=2027)
        self.beta_4a = Cohort.objects.create(organization=self.beta, name="4°A", year=2027)
        self.admin_alfa = User.objects.create_user("admin_alfa", password=PASSWORD)
        Membership.objects.create(user=self.admin_alfa, organization=self.alfa, role="admin")
        self.orient_alfa = User.objects.create_user("orient_alfa", password=PASSWORD)
        Membership.objects.create(user=self.orient_alfa, organization=self.alfa, role="orientador")
        self.admin_beta = User.objects.create_user("admin_beta", password=PASSWORD)
        Membership.objects.create(user=self.admin_beta, organization=self.beta, role="admin")

    def login_staff(self, user):
        self.client.force_login(user)
        session = self.client.session
        session[MFA_SESSION_KEY] = True
        session.save()


class InvitationFlowTests(InstitutionTestCase):
    def test_student_signup_through_invitation_with_explicit_share_choice(self):
        token = issue_invitations(self.alfa, "estudiante", cohort=self.alfa_4a)[0]
        page = self.client.get(f"/invitacion/{token}/")
        self.assertContains(page, "no</strong> verá tus respuestas")
        response = self.client.post(
            f"/invitacion/{token}/",
            {
                "alias": "nuevo_alfa",
                "password": PASSWORD,
                "age_band": "14-17",
                "accept_privacy": "on",
            },
        )
        self.assertEqual(response.status_code, 302)
        enrollment = Enrollment.objects.get(user__username="nuevo_alfa")
        self.assertFalse(enrollment.share_progress)  # compartir exige marcar la casilla
        self.assertEqual(enrollment.cohort, self.alfa_4a)
        self.assertTrue(Invitation.objects.get().used_at)
        self.assertEqual(ConsentRecord.objects.get(user=enrollment.user).basis, "titular")

    def test_reused_invitation_is_rejected(self):
        token = issue_invitations(self.alfa, "estudiante", cohort=self.alfa_4a)[0]
        first = User.objects.create_user("primero")
        accept_invitation(token, first)
        second = User.objects.create_user("segundo")
        with self.assertRaises(InvitationError):
            accept_invitation(token, second)
        self.assertEqual(self.client.get(f"/invitacion/{token}/").status_code, 410)

    def test_expired_and_unknown_invitations_look_the_same(self):
        token = issue_invitations(self.alfa, "estudiante", cohort=self.alfa_4a)[0]
        Invitation.objects.update(expires_at=timezone.now() - timedelta(minutes=1))
        expired = self.client.get(f"/invitacion/{token}/")
        unknown = self.client.get("/invitacion/no-existe/")
        self.assertEqual(expired.status_code, 410)
        self.assertEqual(unknown.status_code, 410)
        self.assertEqual(expired.content, unknown.content)

    def test_seat_limit_is_enforced(self):
        tokens = issue_invitations(self.beta, "estudiante", count=3, cohort=self.beta_4a)
        for index, token in enumerate(tokens[:2]):
            accept_invitation(token, User.objects.create_user(f"beta_{index}"))
        with self.assertRaises(InvitationError) as error:
            accept_invitation(tokens[2], User.objects.create_user("beta_extra"))
        self.assertIn("cupos", str(error.exception))
        self.assertEqual(self.beta.seats_used(), 2)
        self.assertIsNone(Invitation.objects.get(token_hash__isnull=False, used_at=None).used_at)

    def test_under_14_requires_guardian_authorization_on_the_invitation(self):
        plain = issue_invitations(self.alfa, "estudiante", cohort=self.alfa_4a)[0]
        page = self.client.get(f"/invitacion/{plain}/")
        self.assertNotContains(page, "Menos de 14")
        data = {
            "alias": "menor_sin",
            "password": PASSWORD,
            "age_band": "<14",
            "accept_privacy": "on",
        }
        self.assertEqual(self.client.post(f"/invitacion/{plain}/", data).status_code, 400)
        guarded = issue_invitations(
            self.alfa, "estudiante", cohort=self.alfa_4a, guardian_authorization=True
        )[0]
        data["alias"] = "menor_con"
        self.assertEqual(self.client.post(f"/invitacion/{guarded}/", data).status_code, 302)
        consent = ConsentRecord.objects.get(user__username="menor_con")
        self.assertEqual((consent.age_band, consent.basis), ("<14", "representante"))

    def test_staff_invitation_creates_membership_and_requires_mfa(self):
        token = issue_invitations(self.alfa, "orientador")[0]
        response = self.client.post(
            f"/invitacion/{token}/",
            {
                "alias": "orient_nueva",
                "password": PASSWORD,
                "age_band": "18+",
                "accept_privacy": "on",
            },
        )
        self.assertRedirects(
            response, reverse("institution_panel", args=["alfa"]), fetch_redirect_response=False
        )
        self.assertEqual(Membership.objects.get(user__username="orient_nueva").role, "orientador")
        panel = self.client.get(reverse("institution_panel", args=["alfa"]))
        self.assertIn(reverse("mfa_verify"), panel["Location"])

    def test_student_and_staff_roles_do_not_mix(self):
        student = _student("est_alfa", self.alfa_4a)
        staff_token = issue_invitations(self.alfa, "orientador")[0]
        with self.assertRaises(InvitationError):
            accept_invitation(staff_token, student)
        student_token = issue_invitations(self.alfa, "estudiante", cohort=self.alfa_4a)[0]
        with self.assertRaises(InvitationError):
            accept_invitation(student_token, self.admin_alfa)


class PanelAccessTests(InstitutionTestCase):
    def test_zero_cross_tenant_access(self):
        self.login_staff(self.admin_beta)
        for url in [
            reverse("institution_panel", args=["alfa"]),
            reverse("cohort_detail", args=["alfa", self.alfa_4a.pk]),
            reverse("cohort_detail", args=["beta", self.alfa_4a.pk]),
        ]:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 404)
        self.assertEqual(
            self.client.post(
                reverse("cohort_invitations", args=["alfa", self.alfa_4a.pk]),
                {"count": 1, "days": 1},
            ).status_code,
            404,
        )
        self.assertEqual(
            self.client.post(reverse("request_report", args=["beta", self.alfa_4a.pk])).status_code,
            404,
        )
        self.assertEqual(Invitation.objects.filter(organization=self.alfa).count(), 0)

    def test_students_and_anonymous_cannot_open_panels(self):
        student = _student("est_alfa", self.alfa_4a)
        self.client.force_login(student)
        self.assertEqual(
            self.client.get(reverse("institution_panel", args=["alfa"])).status_code, 404
        )
        self.client.logout()
        response = self.client.get(reverse("institution_panel", args=["alfa"]))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/acceso/", response["Location"])

    def test_only_admin_creates_cohorts_and_staff_invitations(self):
        self.login_staff(self.orient_alfa)
        url = reverse("institution_panel", args=["alfa"])
        self.assertEqual(self.client.post(url, {"name": "4°B", "year": 2027}).status_code, 404)
        self.assertEqual(
            self.client.post(
                reverse("staff_invitation", args=["alfa"]),
                {"staff-count": 1, "staff-days": 1, "staff-role": "admin"},
            ).status_code,
            404,
        )
        self.login_staff(self.admin_alfa)
        self.assertEqual(self.client.post(url, {"name": "4°B", "year": 2027}).status_code, 302)
        self.assertTrue(Cohort.objects.filter(organization=self.alfa, name="4°B").exists())

    def test_generated_links_are_shown_once_and_only_hashes_are_stored(self):
        self.login_staff(self.orient_alfa)
        response = self.client.post(
            reverse("cohort_invitations", args=["alfa", self.alfa_4a.pk]), {"count": 3, "days": 7}
        )
        links = re.findall(r"/invitacion/([\w-]+)/", response.content.decode())
        self.assertEqual(len(links), 3)
        stored = set(Invitation.objects.values_list("token_hash", flat=True))
        for token in links:
            self.assertNotIn(token, stored)
        detail = self.client.get(reverse("cohort_detail", args=["alfa", self.alfa_4a.pk]))
        for token in links:
            self.assertNotContains(detail, token)


class AggregateReportTests(InstitutionTestCase):
    def test_small_groups_are_suppressed(self):
        for index in range(9):
            _student(f"a{index}", self.alfa_4a)
        report = cohort_report(self.alfa_4a)
        self.assertFalse(report["visible"])
        self.assertEqual(report["stages"], [])
        self.login_staff(self.admin_alfa)
        page = self.client.get(reverse("cohort_detail", args=["alfa", self.alfa_4a.pk]))
        self.assertContains(page, "menos de 10")

    def test_only_authorized_students_count_and_small_cells_are_hidden(self):
        for index in range(12):
            _student(f"si{index}", self.alfa_4a, share=True, complete=index < 7)
        for index in range(5):
            _student(f"no{index}", self.alfa_4a, share=False)
        report = cohort_report(self.alfa_4a)
        self.assertEqual((report["enrolled"], report["authorized"]), (17, 12))
        stages = {stage["key"]: stage for stage in report["stages"]}
        # 7 de 12 completaron: tanto 7 como 5 son menores que 10 → se oculta.
        self.assertTrue(stages["cuestionario"]["suppressed"])
        self.assertIsNone(stages["cuestionario"]["count"])
        # Nadie comparó: 0 se puede mostrar sin identificar a nadie.
        self.assertEqual(stages["comparacion"]["count"], 0)

    def test_panel_never_exposes_aliases_answers_or_ranking(self):
        for index in range(11):
            _student(f"oculto{index}", self.alfa_4a)
        self.login_staff(self.admin_alfa)
        page = self.client.get(reverse("cohort_detail", args=["alfa", self.alfa_4a.pk]))
        content = page.content.decode()
        content = content[content.index("<main") : content.index("</main>")]
        self.assertNotIn("oculto", content)
        self.assertNotIn("RIASEC", content)
        self.assertNotIn("ranking", content.replace("Sin ranking", ""))
        self.assertContains(page, "11 de 11")

    @override_settings(ORIENTA_JOBS_EAGER=True)
    def test_export_goes_through_queue_and_signed_link_is_tenant_bound(self):
        for index in range(10):
            _student(f"exp{index}", self.alfa_4a)
        self.login_staff(self.admin_alfa)
        self.client.post(reverse("request_report", args=["alfa", self.alfa_4a.pk]))
        self.client.post(reverse("request_report", args=["alfa", self.alfa_4a.pk]))
        job = Job.objects.get(kind="institution_report")  # idempotente por hora
        self.assertEqual(job.status, "done")
        self.assertNotIn("exp0", str(job.result))
        detail = self.client.get(reverse("cohort_detail", args=["alfa", self.alfa_4a.pk]))
        token = re.search(r"firma=([^\"&]+)", detail.content.decode()).group(1)
        from urllib.parse import unquote

        url = reverse("download_report", args=["alfa", job.pk]) + f"?firma={token}"
        csv_response = self.client.get(url)
        self.assertEqual(csv_response.status_code, 200)
        rows = list(csv.reader(io.StringIO(csv_response.content.decode())))
        self.assertEqual(rows[0][0], "curso")
        self.assertNotIn("exp", csv_response.content.decode())
        # Sin firma, con firma alterada o desde otro establecimiento: 404.
        self.assertEqual(
            self.client.get(reverse("download_report", args=["alfa", job.pk])).status_code, 404
        )
        self.assertEqual(self.client.get(url + "x").status_code, 404)
        self.login_staff(self.admin_beta)
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertEqual(
            self.client.get(
                reverse("download_report", args=["beta", job.pk]) + f"?firma={unquote(token)}"
            ).status_code,
            404,
        )


class StudentSideTests(InstitutionTestCase):
    def test_student_can_toggle_sharing_from_dashboard(self):
        student = _student("toggle", self.alfa_4a, share=False)
        self.client.force_login(student)
        dashboard = self.client.get(reverse("dashboard"))
        self.assertContains(dashboard, "Colegio Alfa")
        self.assertContains(dashboard, "No compartes tu avance")
        self.client.post(reverse("share_progress"), {"share": "si"})
        self.assertTrue(Enrollment.objects.get(user=student).share_progress)
        self.client.post(reverse("share_progress"), {"share": "no"})
        self.assertFalse(Enrollment.objects.get(user=student).share_progress)

    def test_staff_dashboard_redirects_to_panel(self):
        self.login_staff(self.admin_alfa)
        response = self.client.get(reverse("dashboard"))
        self.assertRedirects(
            response, reverse("institution_panel", args=["alfa"]), fetch_redirect_response=False
        )


class LifecycleCommandTests(InstitutionTestCase):
    def test_create_institution_issues_one_admin_invitation(self):
        out = StringIO()
        call_command("crear_institucion", "gamma", "Colegio Gamma", "--cupos", "40", stdout=out)
        gamma = Organization.objects.get(slug="gamma")
        self.assertEqual(gamma.seats, 40)
        self.assertEqual(Invitation.objects.get(organization=gamma).role, "admin")
        self.assertIn("/invitacion/", out.getvalue())

    def test_offboarding_is_dry_run_then_removes_tenant_data(self):
        students = [_student(f"baja{i}", self.alfa_4a) for i in range(3)]
        issue_invitations(self.alfa, "estudiante", count=2, cohort=self.alfa_4a)
        other = _student("beta_queda", self.beta_4a)
        call_command("dar_baja_institucion", "alfa", stdout=StringIO())
        self.assertTrue(Organization.objects.get(slug="alfa").active)
        call_command("dar_baja_institucion", "alfa", "--aplicar", stdout=StringIO())
        alfa = Organization.objects.get(slug="alfa")
        self.assertFalse(alfa.active)
        self.assertEqual(alfa.seats, 0)
        self.assertFalse(Membership.objects.filter(organization=alfa).exists())
        self.assertFalse(Invitation.objects.filter(organization=alfa).exists())
        self.assertFalse(User.objects.filter(pk__in=[s.pk for s in students]).exists())
        self.assertTrue(User.objects.filter(pk=other.pk).exists())
        self.assertTrue(Enrollment.objects.filter(user=other).exists())
        self.login_staff(self.admin_alfa)
        self.assertEqual(
            self.client.get(reverse("institution_panel", args=["alfa"])).status_code, 404
        )
