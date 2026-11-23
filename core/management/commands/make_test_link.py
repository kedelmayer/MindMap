from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth.models import User

from core.models import Provider, Route


class Command(BaseCommand):
    help = "Create a test link for a provider's patient (and optionally email it)."

    def add_arguments(self, parser):
        parser.add_argument(
            "--provider-email",
            default="demo_provider@example.com",
            help="Provider login email. Created if it doesn't exist.",
        )
        parser.add_argument(
            "--password",
            default="a-strong-password-123",
            help="Password used only if the provider has to be created.",
        )
        parser.add_argument(
            "--patient-id",
            help="Existing patient ID. If omitted, a new patient is created.",
        )
        parser.add_argument(
            "--days",
            type=int,
            default=None,
            help="Days until the link expires (default: TEST_LINK_VALID_DAYS).",
        )
        parser.add_argument(
            "--email",
            help="Email the link to this address.",
        )
        parser.add_argument(
            "--base-url",
            default="http://127.0.0.1:8000",
            help="Prefix for the printed link.",
        )

    def handle(self, *args, **options):
        # Provider
        email = Provider.normalize_email(options["provider_email"])
        user = User.objects.filter(username__iexact=email).first()

        if user is None:
            try:
                provider = Provider.create_provider(
                    email, options["password"], "Demo Provider"
                )
            except ValidationError as error:
                raise CommandError("; ".join(error.messages))
            self.stdout.write(f"Created provider {email}")
        else:
            provider = getattr(user, "provider_profile", None)
            if provider is None:
                raise CommandError(
                    f"{email} exists but has no Provider profile."
                )

        # Patient
        if options["patient_id"]:
            patient = provider.get_patient(options["patient_id"])
            if patient is None:
                raise CommandError(
                    f"Patient {options['patient_id']} not found for this provider."
                )
        else:
            patient = provider.create_patient()
            self.stdout.write(f"Created patient {patient.patient_id}")

        # Test
        try:
            test = provider.send_test(patient, valid_days=options["days"])
        except ValidationError as error:
            raise CommandError("; ".join(error.messages))

        link = options["base_url"].rstrip("/") + test.get_absolute_url()

        self.stdout.write(self.style.SUCCESS("Test created."))
        self.stdout.write(f"  Test ID:  {test.test_id}")
        self.stdout.write(f"  Expires:  {test.expires_at:%Y-%m-%d %H:%M} UTC")
        self.stdout.write(f"  Link:     {link}")

        # Optional email
        if options["email"]:
            try:
                provider.send_test_link(test, link, options["email"])
                self.stdout.write(f"Emailed link to {options['email']}")
            except Exception as error:
                self.stderr.write(f"Email failed: {error}")