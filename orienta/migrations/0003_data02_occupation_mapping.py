# Generated for DATA-02; preserves all existing catalogue and process tables.

import django.conf
import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("orienta", "0002_alter_source_url_source_source_url_snapshot_unique"),
        migrations.swappable_dependency(django.conf.settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.AddField(
            model_name="campus",
            name="region",
            field=models.CharField(blank=True, max_length=100),
        ),
        migrations.CreateModel(
            name="OccupationDatasetRelease",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("provider", models.CharField(default="O*NET", max_length=40)),
                ("version", models.CharField(max_length=40)),
                ("source_url", models.URLField(max_length=700)),
                ("license_name", models.CharField(max_length=180)),
                ("license_url", models.URLField(max_length=700)),
                ("retrieved_on", models.DateField()),
                ("sha256", models.CharField(max_length=64)),
                ("normalized_sha256", models.CharField(max_length=64)),
                ("is_current", models.BooleanField(default=False)),
                ("imported_at", models.DateTimeField(auto_now_add=True)),
            ],
            options={"ordering": ["-retrieved_on", "provider", "version"]},
        ),
        migrations.CreateModel(
            name="OccupationFamily",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("code", models.CharField(max_length=30)),
                ("title", models.CharField(max_length=180)),
                ("description", models.TextField(blank=True)),
                (
                    "release",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="families",
                        to="orienta.occupationdatasetrelease",
                    ),
                ),
            ],
            options={"ordering": ["title"]},
        ),
        migrations.CreateModel(
            name="Occupation",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("code", models.CharField(max_length=30)),
                ("title", models.CharField(max_length=220)),
                ("description", models.TextField(blank=True)),
                (
                    "release",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="occupations",
                        to="orienta.occupationdatasetrelease",
                    ),
                ),
            ],
            options={"ordering": ["title"]},
        ),
        migrations.CreateModel(
            name="OccupationFamilyMembership",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                (
                    "family",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.PROTECT,
                        to="orienta.occupationfamily",
                    ),
                ),
                (
                    "occupation",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        to="orienta.occupation",
                    ),
                ),
            ],
        ),
        migrations.AddField(
            model_name="occupation",
            name="families",
            field=models.ManyToManyField(
                related_name="occupations",
                through="orienta.OccupationFamilyMembership",
                to="orienta.occupationfamily",
            ),
        ),
        migrations.CreateModel(
            name="OccupationProfileScore",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                (
                    "dimension",
                    models.CharField(
                        choices=[
                            ("R", "Realista"),
                            ("I", "Investigador"),
                            ("A", "Artístico"),
                            ("S", "Social"),
                            ("E", "Emprendedor"),
                            ("C", "Convencional"),
                        ],
                        max_length=1,
                    ),
                ),
                ("value", models.DecimalField(decimal_places=4, max_digits=8)),
                ("source_url", models.URLField(max_length=700)),
                ("source_reference", models.CharField(max_length=180)),
                (
                    "occupation",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="profile_scores",
                        to="orienta.occupation",
                    ),
                ),
            ],
            options={"ordering": ["dimension"]},
        ),
        migrations.CreateModel(
            name="CareerOccupationMapping",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("rationale", models.TextField()),
                ("evidence_url", models.URLField(max_length=700)),
                ("evidence_title", models.CharField(max_length=220)),
                ("evidence_reference", models.CharField(max_length=180)),
                (
                    "confidence",
                    models.CharField(
                        choices=[
                            ("high", "Alta"),
                            ("medium", "Media"),
                            ("low", "Baja"),
                        ],
                        max_length=10,
                    ),
                ),
                (
                    "status",
                    models.CharField(
                        choices=[
                            ("pending", "Pendiente de doble revisión"),
                            ("approved", "Aprobada"),
                            ("rejected", "Rechazada"),
                        ],
                        default="pending",
                        max_length=10,
                    ),
                ),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                (
                    "career",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="occupation_mappings",
                        to="orienta.career",
                    ),
                ),
                (
                    "created_by",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="created_occupation_mappings",
                        to=django.conf.settings.AUTH_USER_MODEL,
                    ),
                ),
                (
                    "occupation",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="career_mappings",
                        to="orienta.occupation",
                    ),
                ),
            ],
            options={"ordering": ["career__name", "occupation__title"]},
        ),
        migrations.CreateModel(
            name="MappingOffer",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                (
                    "mapping",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="offer_links",
                        to="orienta.careeroccupationmapping",
                    ),
                ),
                (
                    "offer",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.PROTECT,
                        to="orienta.offer",
                    ),
                ),
            ],
        ),
        migrations.CreateModel(
            name="MappingReview",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                (
                    "decision",
                    models.CharField(
                        choices=[("approve", "Aprobar"), ("reject", "Rechazar")],
                        max_length=8,
                    ),
                ),
                ("comment", models.TextField()),
                ("reviewed_at", models.DateTimeField(auto_now_add=True)),
                (
                    "mapping",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="reviews",
                        to="orienta.careeroccupationmapping",
                    ),
                ),
                (
                    "reviewer",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.PROTECT,
                        to=django.conf.settings.AUTH_USER_MODEL,
                    ),
                ),
            ],
            options={"ordering": ["reviewed_at"]},
        ),
        migrations.AddConstraint(
            model_name="occupationdatasetrelease",
            constraint=models.UniqueConstraint(
                fields=("provider", "version", "sha256"),
                name="occupation_release_version_hash_unique",
            ),
        ),
        migrations.AddConstraint(
            model_name="occupationdatasetrelease",
            constraint=models.UniqueConstraint(
                condition=models.Q(is_current=True),
                fields=("provider",),
                name="one_current_occupation_release_per_provider",
            ),
        ),
        migrations.AddConstraint(
            model_name="occupationfamily",
            constraint=models.UniqueConstraint(
                fields=("release", "code"),
                name="occupation_family_release_code_unique",
            ),
        ),
        migrations.AddConstraint(
            model_name="occupation",
            constraint=models.UniqueConstraint(
                fields=("release", "code"),
                name="occupation_release_code_unique",
            ),
        ),
        migrations.AddConstraint(
            model_name="occupationfamilymembership",
            constraint=models.UniqueConstraint(
                fields=("occupation", "family"),
                name="occupation_family_membership_unique",
            ),
        ),
        migrations.AddConstraint(
            model_name="occupationprofilescore",
            constraint=models.UniqueConstraint(
                fields=("occupation", "dimension"),
                name="occupation_score_dimension_unique",
            ),
        ),
        migrations.AddConstraint(
            model_name="careeroccupationmapping",
            constraint=models.UniqueConstraint(
                fields=("career", "occupation"),
                name="career_occupation_mapping_unique",
            ),
        ),
        migrations.AddConstraint(
            model_name="mappingoffer",
            constraint=models.UniqueConstraint(
                fields=("mapping", "offer"),
                name="mapping_offer_unique",
            ),
        ),
        migrations.AddConstraint(
            model_name="mappingreview",
            constraint=models.UniqueConstraint(
                fields=("mapping", "reviewer"),
                name="mapping_reviewer_unique",
            ),
        ),
    ]
