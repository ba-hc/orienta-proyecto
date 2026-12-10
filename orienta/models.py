import uuid
from django.conf import settings
from django.db import models


class Campus(models.Model):
    name = models.CharField(max_length=70, unique=True)
    # Se completa solo cuando la región haya sido verificada para el campus.
    region = models.CharField(max_length=100, blank=True)

    def __str__(self):
        return self.name


class Career(models.Model):
    name = models.CharField(max_length=180, unique=True)


class Source(models.Model):
    url = models.URLField(max_length=700)
    title = models.CharField(max_length=180)
    retrieved = models.DateField()
    sha256 = models.CharField(max_length=64)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["url", "sha256"], name="source_url_snapshot_unique")
        ]


class Offer(models.Model):
    code = models.CharField(max_length=20)
    career = models.ForeignKey(Career, on_delete=models.PROTECT)
    campus = models.ForeignKey(Campus, on_delete=models.PROTECT)
    cycle = models.PositiveIntegerField()
    source = models.ForeignKey(Source, on_delete=models.PROTECT)
    source_page = models.PositiveIntegerField()
    active = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["code", "cycle"], name="offer_code_cycle_unique")
        ]
        ordering = ["career__name", "campus__name"]

    def __str__(self):
        return f"{self.career.name} · {self.campus.name} ({self.code})"


class Datum(models.Model):
    offer = models.ForeignKey(Offer, related_name="data", on_delete=models.CASCADE)
    dimension = models.CharField(max_length=30)
    value = models.DecimalField(max_digits=12, decimal_places=2, null=True)
    unit = models.CharField(max_length=35)
    period = models.CharField(max_length=35)
    source = models.ForeignKey(Source, on_delete=models.PROTECT)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["offer", "dimension"], name="datum_offer_dimension_unique"
            )
        ]


class Process(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    owner = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    instrument_version = models.CharField(max_length=45, default="ORIENTA-EXPLORA-1")
    scoring_version = models.CharField(max_length=45, default="LEGACY-12-V1")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class InterestResponse(models.Model):
    process = models.ForeignKey(Process, related_name="responses", on_delete=models.CASCADE)
    item = models.PositiveSmallIntegerField()
    encrypted_value = models.BinaryField()

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["process", "item"], name="response_process_item_unique")
        ]


class RiasecResult(models.Model):
    """Perfil RIASEC materializado únicamente al completar los 30 ítems válidos."""

    process = models.OneToOneField(Process, related_name="riasec_result", on_delete=models.CASCADE)
    instrument_version = models.CharField(max_length=45)
    scoring_version = models.CharField(max_length=45)
    idempotency_key = models.CharField(max_length=64, unique=True)
    score_r = models.PositiveSmallIntegerField()
    score_i = models.PositiveSmallIntegerField()
    score_a = models.PositiveSmallIntegerField()
    score_s = models.PositiveSmallIntegerField()
    score_e = models.PositiveSmallIntegerField()
    score_c = models.PositiveSmallIntegerField()
    ties = models.JSONField(default=list)
    computed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.CheckConstraint(condition=models.Q(score_r__lte=20), name="riasec_r_range"),
            models.CheckConstraint(condition=models.Q(score_i__lte=20), name="riasec_i_range"),
            models.CheckConstraint(condition=models.Q(score_a__lte=20), name="riasec_a_range"),
            models.CheckConstraint(condition=models.Q(score_s__lte=20), name="riasec_s_range"),
            models.CheckConstraint(condition=models.Q(score_e__lte=20), name="riasec_e_range"),
            models.CheckConstraint(condition=models.Q(score_c__lte=20), name="riasec_c_range"),
        ]

    def as_dict(self) -> dict[str, int]:
        return {
            "R": self.score_r,
            "I": self.score_i,
            "A": self.score_a,
            "S": self.score_s,
            "E": self.score_e,
            "C": self.score_c,
        }


class Priority(models.Model):
    process = models.ForeignKey(Process, related_name="priorities", on_delete=models.CASCADE)
    dimension = models.CharField(max_length=30)
    level = models.PositiveSmallIntegerField()

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["process", "dimension"], name="priority_process_dimension_unique"
            ),
            models.CheckConstraint(condition=models.Q(level__lte=3), name="priority_level_range"),
        ]


class SavedOffer(models.Model):
    process = models.ForeignKey(Process, related_name="saved", on_delete=models.CASCADE)
    offer = models.ForeignKey(Offer, on_delete=models.CASCADE)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["process", "offer"], name="saved_process_offer_unique")
        ]


class Comparison(models.Model):
    process = models.OneToOneField(Process, on_delete=models.CASCADE)
    offer_a = models.ForeignKey(Offer, related_name="comparisons_a", on_delete=models.CASCADE)
    offer_b = models.ForeignKey(Offer, related_name="comparisons_b", on_delete=models.CASCADE)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=~models.Q(offer_a=models.F("offer_b")), name="comparison_distinct_offers"
            )
        ]


class AuditEvent(models.Model):
    """Solo tipo/fecha/correlación; sin identidad ni respuestas."""

    kind = models.CharField(max_length=35)
    correlation = models.UUIDField(default=uuid.uuid4)
    created_at = models.DateTimeField(auto_now_add=True)


class OccupationDatasetRelease(models.Model):
    """Snapshot inmutable de una fuente ocupacional y su licencia."""

    provider = models.CharField(max_length=40, default="O*NET")
    version = models.CharField(max_length=40)
    source_url = models.URLField(max_length=700)
    license_name = models.CharField(max_length=180)
    license_url = models.URLField(max_length=700)
    retrieved_on = models.DateField()
    sha256 = models.CharField(max_length=64)
    normalized_sha256 = models.CharField(max_length=64)
    is_current = models.BooleanField(default=False)
    imported_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["provider", "version", "sha256"],
                name="occupation_release_version_hash_unique",
            ),
            models.UniqueConstraint(
                fields=["provider"],
                condition=models.Q(is_current=True),
                name="one_current_occupation_release_per_provider",
            ),
        ]
        ordering = ["-retrieved_on", "provider", "version"]

    def __str__(self):
        return f"{self.provider} {self.version}"


class OccupationFamily(models.Model):
    release = models.ForeignKey(
        OccupationDatasetRelease, related_name="families", on_delete=models.PROTECT
    )
    code = models.CharField(max_length=30)
    title = models.CharField(max_length=180)
    description = models.TextField(blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["release", "code"], name="occupation_family_release_code_unique"
            )
        ]
        ordering = ["title"]

    def __str__(self):
        return self.title


class Occupation(models.Model):
    release = models.ForeignKey(
        OccupationDatasetRelease, related_name="occupations", on_delete=models.PROTECT
    )
    code = models.CharField(max_length=30)
    title = models.CharField(max_length=220)
    description = models.TextField(blank=True)
    families = models.ManyToManyField(
        OccupationFamily, through="OccupationFamilyMembership", related_name="occupations"
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["release", "code"], name="occupation_release_code_unique"
            )
        ]
        ordering = ["title"]

    def __str__(self):
        return f"{self.title} ({self.code})"


class OccupationFamilyMembership(models.Model):
    occupation = models.ForeignKey(Occupation, on_delete=models.CASCADE)
    family = models.ForeignKey(OccupationFamily, on_delete=models.PROTECT)

    def clean(self):
        from django.core.exceptions import ValidationError

        if self.occupation_id and self.family_id:
            if self.occupation.release_id != self.family.release_id:
                raise ValidationError(
                    "La familia y la ocupación deben pertenecer a la misma versión."
                )

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["occupation", "family"], name="occupation_family_membership_unique"
            )
        ]


class OccupationProfileScore(models.Model):
    """Puntuación RIASEC de una ocupación; nunca es una respuesta del usuario."""

    DIMENSIONS = [
        ("R", "Realista"),
        ("I", "Investigador"),
        ("A", "Artístico"),
        ("S", "Social"),
        ("E", "Emprendedor"),
        ("C", "Convencional"),
    ]
    occupation = models.ForeignKey(
        Occupation, related_name="profile_scores", on_delete=models.CASCADE
    )
    dimension = models.CharField(max_length=1, choices=DIMENSIONS)
    value = models.DecimalField(max_digits=8, decimal_places=4)
    source_url = models.URLField(max_length=700)
    source_reference = models.CharField(max_length=180)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["occupation", "dimension"], name="occupation_score_dimension_unique"
            )
        ]
        ordering = ["dimension"]


class CareerOccupationMapping(models.Model):
    CONFIDENCE = [("high", "Alta"), ("medium", "Media"), ("low", "Baja")]
    STATUS = [
        ("pending", "Pendiente de doble revisión"),
        ("approved", "Aprobada"),
        ("rejected", "Rechazada"),
    ]
    career = models.ForeignKey(Career, related_name="occupation_mappings", on_delete=models.PROTECT)
    occupation = models.ForeignKey(
        Occupation, related_name="career_mappings", on_delete=models.PROTECT
    )
    rationale = models.TextField()
    evidence_url = models.URLField(max_length=700)
    evidence_title = models.CharField(max_length=220)
    evidence_reference = models.CharField(max_length=180)
    confidence = models.CharField(max_length=10, choices=CONFIDENCE)
    status = models.CharField(max_length=10, choices=STATUS, default="pending")
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        related_name="created_occupation_mappings",
        on_delete=models.SET_NULL,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["career", "occupation"], name="career_occupation_mapping_unique"
            )
        ]
        ordering = ["career__name", "occupation__title"]

    def clean(self):
        from django.core.exceptions import ValidationError
        from urllib.parse import urlparse

        if self.evidence_url and urlparse(self.evidence_url).scheme != "https":
            raise ValidationError({"evidence_url": "La evidencia debe usar HTTPS."})
        if self.career_id and self.occupation_id:
            if not self.rationale or not self.evidence_title or not self.evidence_reference:
                raise ValidationError("La correspondencia requiere justificación y referencia.")
        if self.status != "pending":
            if not self.pk:
                raise ValidationError(
                    "Una correspondencia nueva debe comenzar pendiente de revisión."
                )
            decisions = list(self.reviews.values_list("decision", flat=True))
            if len(decisions) < 2:
                raise ValidationError("Se requieren dos revisiones independientes.")
            if self.status == "approved" and "reject" in decisions:
                raise ValidationError("Una correspondencia rechazada no puede aprobarse.")
            if self.status == "rejected" and "reject" not in decisions:
                raise ValidationError("Se requiere al menos un rechazo para rechazarla.")

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.career.name} → {self.occupation.title}"


class MappingOffer(models.Model):
    mapping = models.ForeignKey(
        CareerOccupationMapping, related_name="offer_links", on_delete=models.CASCADE
    )
    offer = models.ForeignKey(Offer, on_delete=models.PROTECT)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["mapping", "offer"], name="mapping_offer_unique")
        ]

    def clean(self):
        from django.core.exceptions import ValidationError

        if self.mapping_id and self.offer_id:
            if self.mapping.career_id != self.offer.career_id:
                raise ValidationError(
                    "La oferta debe pertenecer a la carrera de la correspondencia."
                )

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)


class MappingReview(models.Model):
    DECISIONS = [("approve", "Aprobar"), ("reject", "Rechazar")]
    mapping = models.ForeignKey(
        CareerOccupationMapping, related_name="reviews", on_delete=models.CASCADE
    )
    reviewer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    decision = models.CharField(max_length=8, choices=DECISIONS)
    comment = models.TextField()
    reviewed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["mapping", "reviewer"], name="mapping_reviewer_unique")
        ]
        ordering = ["reviewed_at"]


# --------------------------------------------------------------------------- ENG-02
class ConsentRecord(models.Model):
    """Aceptación versionada del aviso de privacidad. Solo tramo de edad, nunca la fecha."""

    AGE_BANDS = [("18+", "18 años o más"), ("14-17", "Entre 14 y 17 años"), ("<14", "Menos de 14")]
    BASES = [
        ("titular", "Consentimiento del titular"),
        ("representante", "Autorización del representante registrada por el establecimiento"),
    ]
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, related_name="consents", on_delete=models.CASCADE
    )
    notice_version = models.CharField(max_length=40)
    age_band = models.CharField(max_length=5, choices=AGE_BANDS)
    basis = models.CharField(max_length=15, choices=BASES, default="titular")
    accepted_at = models.DateTimeField(auto_now_add=True)
    revoked_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-accepted_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "notice_version"], name="consent_user_version_unique"
            )
        ]


class ThrottleBucket(models.Model):
    """Contador de intentos fallidos por clave seudonimizada (HMAC de IP o alias)."""

    key = models.CharField(max_length=64, unique=True)
    window_start = models.DateTimeField()
    count = models.PositiveIntegerField(default=0)


class TOTPDevice(models.Model):
    """Segundo factor de cuentas con privilegios. El secreto se guarda cifrado (AES-GCM)."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, related_name="totp_device", on_delete=models.CASCADE
    )
    encrypted_secret = models.BinaryField()
    confirmed = models.BooleanField(default=False)
    last_counter = models.BigIntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)


class DeletionTombstone(models.Model):
    """Seudónimo HMAC de una cuenta suprimida; permite reaplicar la supresión tras restaurar."""

    subject = models.CharField(max_length=64, unique=True)
    deleted_at = models.DateTimeField(auto_now_add=True)


# --------------------------------------------------------------------------- ENG-03
class Job(models.Model):
    """Trabajo durable e idempotente. El payload solo admite identificadores, nunca PII."""

    STATUS = [
        ("pending", "Pendiente"),
        ("running", "En ejecución"),
        ("done", "Terminado"),
        ("dead", "Agotó reintentos (DLQ)"),
    ]
    kind = models.CharField(max_length=40)
    idempotency_key = models.CharField(max_length=64, unique=True)
    payload = models.JSONField(default=dict)
    status = models.CharField(max_length=10, choices=STATUS, default="pending")
    attempts = models.PositiveSmallIntegerField(default=0)
    max_attempts = models.PositiveSmallIntegerField(default=4)
    run_after = models.DateTimeField()
    locked_by = models.CharField(max_length=64, blank=True)
    locked_at = models.DateTimeField(null=True, blank=True)
    # Solo la clase de la excepción: los mensajes pueden contener datos personales.
    last_error = models.CharField(max_length=80, blank=True)
    result = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    finished_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        indexes = [models.Index(fields=["status", "run_after"], name="job_status_run_after")]
        ordering = ["created_at"]


class WorkerHeartbeat(models.Model):
    """Último latido de cada worker, para alertar si la cola deja de procesarse."""

    worker = models.CharField(max_length=64, unique=True)
    seen_at = models.DateTimeField()
    processed = models.PositiveIntegerField(default=0)


class BackupRecord(models.Model):
    """Registro de cada respaldo verificado (RPO observable)."""

    created_at = models.DateTimeField(auto_now_add=True)
    file_name = models.CharField(max_length=200)
    sha256 = models.CharField(max_length=64)
    size_bytes = models.BigIntegerField()
    verified = models.BooleanField(default=False)


# --------------------------------------------------------------------------- DATA-01
class DataBatch(models.Model):
    """Lote publicado de atributos, con el estado previo para poder revertirlo (rollback)."""

    kind = models.CharField(max_length=30)
    input_sha256 = models.CharField(max_length=64)
    rows = models.PositiveIntegerField()
    previous = models.JSONField(default=list)
    applied_at = models.DateTimeField(auto_now_add=True)
    reverted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-applied_at"]


# --------------------------------------------------------------------------- PROD-02
class Organization(models.Model):
    """Establecimiento cliente (tenant). Los cupos limitan los estudiantes vinculados."""

    name = models.CharField(max_length=160)
    slug = models.SlugField(max_length=60, unique=True)
    seats = models.PositiveIntegerField(default=0)
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    offboarded_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return self.name

    def seats_used(self) -> int:
        return Enrollment.objects.filter(cohort__organization=self).count()


class Membership(models.Model):
    """Rol institucional de una cuenta de personal del establecimiento."""

    ROLES = [("admin", "Administración"), ("orientador", "Orientación")]
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, related_name="memberships", on_delete=models.CASCADE
    )
    organization = models.ForeignKey(
        Organization, related_name="memberships", on_delete=models.CASCADE
    )
    role = models.CharField(max_length=12, choices=ROLES)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["user", "organization"], name="membership_unique")
        ]


class Cohort(models.Model):
    organization = models.ForeignKey(Organization, related_name="cohorts", on_delete=models.CASCADE)
    name = models.CharField(max_length=80)
    year = models.PositiveSmallIntegerField()

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["organization", "name", "year"], name="cohort_org_name_year_unique"
            )
        ]
        ordering = ["-year", "name"]

    def __str__(self):
        return f"{self.name} {self.year}"


class Invitation(models.Model):
    """Invitación de un solo uso. Solo se guarda el hash del token, nunca el token."""

    ROLES = [
        ("estudiante", "Estudiante"),
        ("orientador", "Orientación"),
        ("admin", "Administración"),
    ]
    organization = models.ForeignKey(
        Organization, related_name="invitations", on_delete=models.CASCADE
    )
    cohort = models.ForeignKey(
        Cohort, null=True, blank=True, related_name="invitations", on_delete=models.CASCADE
    )
    role = models.CharField(max_length=12, choices=ROLES)
    token_hash = models.CharField(max_length=64, unique=True)
    expires_at = models.DateTimeField()
    # El establecimiento declara haber obtenido la autorización del representante legal
    # (menores de 14 años, art. 16 quáter Ley 19.628 modificada por Ley 21.719).
    guardian_authorization = models.BooleanField(default=False)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        related_name="+",
        on_delete=models.SET_NULL,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    used_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=~models.Q(role="estudiante") | models.Q(cohort__isnull=False),
                name="student_invitation_requires_cohort",
            )
        ]


class Enrollment(models.Model):
    """Vínculo estudiante–curso. Compartir el avance requiere autorización explícita."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, related_name="enrollment", on_delete=models.CASCADE
    )
    cohort = models.ForeignKey(Cohort, related_name="enrollments", on_delete=models.CASCADE)
    joined_at = models.DateTimeField(auto_now_add=True)
    share_progress = models.BooleanField(default=False)
    share_changed_at = models.DateTimeField(null=True, blank=True)
