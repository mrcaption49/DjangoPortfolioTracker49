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
    COMPOUNDING = [(4, "Reinvested, quarterly"), (12, "Reinvested, monthly"), (2, "Reinvested, half-yearly"),
                   (1, "Reinvested, yearly"), (-12, "Paid out monthly"), (-4, "Paid out quarterly"),
                   (0, "Simple interest at maturity")]
    principal = models.DecimalField(max_digits=14, decimal_places=2, validators=[MinValueValidator(1)])
    start_date = models.DateField()
    years = models.PositiveSmallIntegerField(default=1, validators=[MaxValueValidator(30)])
    months = models.PositiveSmallIntegerField(default=0, validators=[MaxValueValidator(120)])
    days = models.PositiveSmallIntegerField(default=0, validators=[MaxValueValidator(3650)])
    compounding = models.SmallIntegerField(choices=COMPOUNDING, default=4)
    logo = models.TextField(blank=True, validators=[RegexValidator(r"^data:image/png;base64,[A-Za-z0-9+/=]+$")])

    @property
    def maturity_date(self):
        total = self.start_date.month - 1 + 12 * self.years + self.months
        year, month = self.start_date.year + total // 12, total % 12 + 1
        day = min(self.start_date.day, calendar.monthrange(year, month)[1])
        return date(year, month, day) + timedelta(days=self.days)

    @property
    def maturity_value(self):
        """Principal plus all interest (for payout FDs, including the payouts). Same rules as the page."""
        start, end, n = self.start_date, self.maturity_date, self.compounding
        p, r = float(self.principal), float(self.rate) / 100
        t = (end - start).days / 365
        if n > 0:
            def period_end(k):
                total = start.month - 1 + k * 12 // n
                year, month = start.year + total // 12, total % 12 + 1
                return date(year, month, min(start.day, calendar.monthrange(year, month)[1]))
            k = 0
            while period_end(k + 1) <= end:
                k += 1
            return round(p * (1 + r / n) ** k * (1 + r * (end - period_end(k)).days / 365))
        if n == -12:  # monthly payout is discounted from the quarterly rate
            return round(p + p * ((1 + r / 4) ** (1 / 3) - 1) * 12 * t)
        return round(p * (1 + r * t))


class SavingsAccount(Holding):
    balance = models.DecimalField(max_digits=14, decimal_places=2, validators=[MinValueValidator(0)])


class MutualFund(models.Model):
    CATEGORIES = [(c, c) for c in ("Equity", "Index", "ELSS", "Hybrid", "Debt", "Other")]
    uid = models.CharField(max_length=40, editable=False, blank=True)
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    fund_house = models.CharField(max_length=40)
    scheme = models.CharField(max_length=80)
    category = models.CharField(max_length=10, choices=CATEGORIES, default="Equity")
    invested = models.DecimalField(max_digits=14, decimal_places=2, validators=[MinValueValidator(1)])
    current_value = models.DecimalField(max_digits=14, decimal_places=2, validators=[MinValueValidator(0)])
    monthly_sip = models.DecimalField(max_digits=12, decimal_places=2, default=0, validators=[MinValueValidator(0)])

    @property
    def gain(self):
        return self.current_value - self.invested

    def __str__(self):
        return self.scheme


class Owned(models.Model):
    uid = models.CharField(max_length=40, editable=False, blank=True)
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    held_at = models.CharField(max_length=40)

    class Meta:
        abstract = True

    def __str__(self):
        return self.held_at


def money():
    return models.DecimalField(max_digits=14, decimal_places=2, validators=[MinValueValidator(0)])


class EPFAccount(Owned):
    balance = money()
    your_monthly = money()
    employer_monthly = money()
    rate = models.DecimalField(max_digits=5, decimal_places=2, validators=[MinValueValidator(0), MaxValueValidator(25)])


class GoldHolding(Owned):
    KINDS = [(k, k) for k in ("Jewellery", "Coin or bar", "Digital gold", "Sovereign Gold Bond", "Gold ETF")]
    kind = models.CharField(max_length=20, choices=KINDS)
    purity = models.CharField(max_length=3, choices=[(p, p) for p in ("24K", "22K", "18K")])
    grams = models.DecimalField(max_digits=10, decimal_places=3, validators=[MinValueValidator(0)])
    amount_paid = money()
    rate_per_gram = money()

    @property
    def current_value(self):
        return round(self.grams * self.rate_per_gram, 2)
