"""Alta de un establecimiento con cupos y la invitación de su primera administración."""

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from orienta.institutions import issue_invitations
from orienta.models import Organization


class Command(BaseCommand):
    help = "Crea un establecimiento y emite una invitación de administración (se muestra una vez)."

    def add_arguments(self, parser):
        parser.add_argument("slug")
        parser.add_argument("nombre")
        parser.add_argument("--cupos", type=int, required=True)
        parser.add_argument("--dias", type=int, default=7)
        parser.add_argument("--url-base", default="https://localhost")

    def handle(self, *args, **options):
        if options["cupos"] < 1:
            raise CommandError("Los cupos deben ser al menos 1.")
        with transaction.atomic():
            organization, created = Organization.objects.get_or_create(
                slug=options["slug"],
                defaults={"name": options["nombre"], "seats": options["cupos"]},
            )
            if not created:
                organization.seats = options["cupos"]
                organization.save(update_fields=["seats"])
            token = issue_invitations(organization, "admin", days=options["dias"])[0]
        state = "creado" if created else "actualizado"
        self.stdout.write(
            f"Establecimiento {organization.slug} {state} con {organization.seats} cupos."
        )
        self.stdout.write(
            f"Invitación de administración (un uso, {options['dias']} días): "
            f"{options['url_base'].rstrip('/')}/invitacion/{token}/"
        )
