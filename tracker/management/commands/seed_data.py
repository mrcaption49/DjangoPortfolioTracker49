import secrets
from datetime import date, timedelta
from django.conf import settings
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand, CommandError
from tracker.models import EPFAccount, FixedDeposit, GoldHolding, MutualFund, SavingsAccount

# bank, nickname, principal, rate, days ago it started, years, months
FDS = [
    ("SBI", "Emergency fund", 200000, "6.50", 300, 1, 0),
    ("HDFC", "Long term", 500000, "6.45", 120, 3, 0),
    ("ICICI", "Tax planning", 150000, "6.70", 45, 5, 0),
    ("Axis", "Vacation", 100000, "6.25", 200, 0, 9),
]
# bank, nickname, balance, rate
SAVINGS = [
    ("SBI", "Salary account", 85000, "2.50"),
    ("HDFC", "Household", 40000, "3.00"),
]


class Command(BaseCommand):
    help = "Add sample fixed deposits and savings accounts (safe to run again)."

    def add_arguments(self, parser):
        parser.add_argument("--username", default="demo", help="who owns the sample data")
        parser.add_argument("--force", action="store_true", help="allow when DEBUG is off")

    def handle(self, *args, username, force, **options):
        if not (settings.DEBUG or force):
            raise CommandError("DEBUG is off. Use --force to seed sample data here.")
        user = User.objects.filter(username=username).first()
        if not user:
            password = secrets.token_urlsafe(9)
            user = User.objects.create_superuser(username, "", password)
            self.stdout.write(f"Created login  username: {username}  password: {password}")

        today = date.today()
        for i, (bank, nick, principal, rate, ago, years, months) in enumerate(FDS, 1):
            FixedDeposit.objects.get_or_create(owner=user, uid=f"fdseed{i}", defaults=dict(
                bank=bank, nickname=nick, principal=principal, rate=rate,
                start_date=today - timedelta(days=ago), years=years, months=months))
        for i, (bank, nick, balance, rate) in enumerate(SAVINGS, 1):
            SavingsAccount.objects.get_or_create(owner=user, uid=f"savseed{i}", defaults=dict(
                bank=bank, nickname=nick, balance=balance, rate=rate))
        MutualFund.objects.get_or_create(owner=user, uid="mfseed1", defaults=dict(
            fund_house="HDFC", scheme="Sample Index Fund", category="Index",
            invested=60000, current_value=66500, monthly_sip=5000))
        EPFAccount.objects.get_or_create(owner=user, uid="epfseed1", defaults=dict(
            held_at="Sample employer", balance=250000, your_monthly=3600, employer_monthly=1100, rate=8))
        GoldHolding.objects.get_or_create(owner=user, uid="goldseed1", defaults=dict(
            held_at="Home locker", kind="Coin or bar", purity="24K", grams=10,
            amount_paid=70000, rate_per_gram=8000))
        self.stdout.write(self.style.SUCCESS(f"Sample data ready for {username}."))
