from django.conf import settings
from django.contrib.staticfiles.views import serve
from django.urls import path, re_path

from . import operations, views, views_institution

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("acceso/", views.account, name="account"),
    path("intereses/", views.interests, name="interests"),
    path("prioridades/", views.priorities, name="priorities"),
    path("catalogo/", views.catalog, name="catalog"),
    path("ocupaciones/", views.occupation_catalog, name="occupation_catalog"),
    path(
        "ocupaciones/sugerencias/",
        views.occupation_suggestions,
        name="occupation_suggestions",
    ),
    path(
        "ocupaciones/<int:occupation_id>/",
        views.occupation_detail,
        name="occupation_detail",
    ),
    path(
        "ocupaciones/cobertura-regional/",
        views.regional_coverage,
        name="regional_coverage",
    ),
    path(
        "ocupaciones/revisiones/",
        views.mapping_review_queue,
        name="mapping_review_queue",
    ),
    path(
        "ocupaciones/revisiones/<int:mapping_id>/",
        views.review_mapping,
        name="review_mapping",
    ),
    path("catalogo/<int:offer_id>/", views.detail, name="detail"),
    path("catalogo/<int:offer_id>/guardar/", views.save_offer, name="save_offer"),
    path("catalogo/<int:offer_id>/retirar/", views.remove_offer, name="remove_offer"),
    path("guardados/", views.saved, name="saved"),
    path("comparar/", views.comparison, name="comparison"),
    path("proceso/<uuid:process_id>/", views.process_snapshot, name="snapshot"),
    path("proceso/<uuid:process_id>/eliminar/", views.delete_process, name="delete"),
    path("proceso/<uuid:process_id>/informe.pdf", views.process_report_pdf, name="report_pdf"),
    path("salir/", views.end_session, name="logout"),
    # PROD-02 · panel institucional
    path("invitacion/<str:token>/", views_institution.invitation_accept, name="invitation"),
    path("institucion/<slug:slug>/", views_institution.institution_panel, name="institution_panel"),
    path(
        "institucion/<slug:slug>/personal/",
        views_institution.staff_invitation,
        name="staff_invitation",
    ),
    path(
        "institucion/<slug:slug>/cursos/<int:cohort_id>/",
        views_institution.cohort_detail,
        name="cohort_detail",
    ),
    path(
        "institucion/<slug:slug>/cursos/<int:cohort_id>/invitaciones/",
        views_institution.cohort_invitations,
        name="cohort_invitations",
    ),
    path(
        "institucion/<slug:slug>/cursos/<int:cohort_id>/reportes/",
        views_institution.request_report,
        name="request_report",
    ),
    path(
        "institucion/<slug:slug>/reportes/<int:job_id>/",
        views_institution.download_report,
        name="download_report",
    ),
    path("mi-establecimiento/compartir/", views_institution.share_progress, name="share_progress"),
    path("health/", views.health, name="health"),
    path("health/ready/", operations.health_ready, name="health_ready"),
    path("ops/metrics", operations.metrics, name="metrics"),
    path("privacidad/", views.privacy_notice, name="privacy"),
    path("terminos/", views.terms, name="terms"),
    path("para-establecimientos/", views.for_institutions, name="for_institutions"),
    path("mis-datos/exportar/", views.export_my_data, name="export_my_data"),
    path("seguridad/mfa/", views.mfa_verify, name="mfa_verify"),
    path("seguridad/mfa/configurar/", views.mfa_setup, name="mfa_setup"),
]
if not settings.IS_DEPLOYED:
    # Solo dev/ci en loopback. En staging/prod WhiteNoise sirve STATIC_ROOT tras collectstatic.
    urlpatterns += [re_path(r"^static/(?P<path>.*)$", serve, {"insecure": True})]
