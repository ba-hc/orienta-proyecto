from django.contrib import admin
from django.urls import path, re_path
from django.views.static import serve
from orienta import views
from orienta.operations import healthz_view

urlpatterns = [
    path("admin/", admin.site.urls),
    path("healthz/", healthz_view, name="healthz"),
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
    path("health/", views.health, name="health"),
]
# Solo servidor académico loopback; en operación se usa un servidor estático.
urlpatterns += [re_path(r"^static/(?P<path>.*)$", serve, {"insecure": True})]
