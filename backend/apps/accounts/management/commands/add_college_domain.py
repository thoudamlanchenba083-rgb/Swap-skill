from django.core.management.base import BaseCommand

from apps.accounts.models import AllowedCollegeDomain


class Command(BaseCommand):
    help = "Add (or update) an allow-listed college email domain."

    def add_arguments(self, parser):
        parser.add_argument("domain", help="e.g. mit.edu")
        parser.add_argument("college_name", help='e.g. "MIT"')

    def handle(self, *args, domain, college_name, **opts):
        domain = domain.strip().lower().lstrip("@")
        obj, created = AllowedCollegeDomain.objects.update_or_create(
            domain=domain, defaults={"college_name": college_name, "is_active": True}
        )
        self.stdout.write(self.style.SUCCESS(f"{'Added' if created else 'Updated'} {obj}"))
