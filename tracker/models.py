import calendar
from datetime import date, timedelta
from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator, RegexValidator
from django.db import models


class Holding(models.Model):
    uid = models.CharField(max_length=40, editable=False, blank=True)
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    bank = models.CharField(max_length=40)
    nickname = models.CharField(max_length=40, blank=True)
    rate = models.DecimalField("Interest % a year", max_digits=5, decimal_places=2,
                               validators=[MinValueValidator(0), MaxValueValidator(25)])

    class Meta:
        abstract = True

    def __str__(self):
        return f"{self.bank} {self.nickname}".strip()


class FixedDeposit(Holding):
    COMPOUNDING = [(4, "Quarterly"), (12, "Monthly"), (2, "Half-yearly"), (1, "Yearly"), (0, "Paid out / simple")]
    principal = models.DecimalField(max_digits=14, decimal_places=2, validators=[MinValueValidator(1)])
    start_date = models.DateField()
    years = models.PositiveSmallIntegerField(default=1, validators=[MaxValueValidator(30)])
    months = models.PositiveSmallIntegerField(default=0, validators=[MaxValueValidator(120)])
    days = models.PositiveSmallIntegerField(default=0, validators=[MaxValueValidator(3650)])
    compounding = models.PositiveSmallIntegerField(choices=COMPOUNDING, default=4)
    logo = models.TextField(blank=True, validators=[RegexValidator(r"^data:image/png;base64,[A-Za-z0-9+/=]+$")])

    @property
    def maturity_date(self):
        total = self.start_date.month - 1 + 12 * self.years + self.months
        year, month = self.start_date.year + total // 12, total % 12 + 1
        day = min(self.start_date.day, calendar.monthrange(year, month)[1])
        return date(year, month, day) + timedelta(days=self.days)

    @property
    def maturity_value(self):
        t = (self.maturity_date - self.start_date).days / 365
        p, r, n = float(self.principal), float(self.rate) / 100, self.compounding
        return round(p * (1 + r / n) ** (n * t) if n else p * (1 + r * t))


class SavingsAccount(Holding):
    balance = models.DecimalField(max_digits=14, decimal_places=2, validators=[MinValueValidator(0)])
