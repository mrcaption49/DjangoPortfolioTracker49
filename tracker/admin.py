import uuid
from django.contrib import admin
from .models import EPFAccount, FixedDeposit, GoldHolding, MutualFund, SavingsAccount


class OwnedAdmin(admin.ModelAdmin):
    search_fields = ("bank", "nickname")
    exclude = ("owner",)

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs if request.user.is_superuser else qs.filter(owner=request.user)

    def save_model(self, request, obj, form, change):
        if not change:
            obj.owner = request.user
        if not obj.uid:
            obj.uid = f"{self.prefix}{uuid.uuid4().hex[:16]}"
        super().save_model(request, obj, form, change)


@admin.register(FixedDeposit)
class FixedDepositAdmin(OwnedAdmin):
    prefix = "fd"
    list_display = ("bank", "nickname", "principal", "rate", "start_date", "maturity_date", "maturity_value", "owner")
    list_filter = ("bank", "compounding")
    date_hierarchy = "start_date"


@admin.register(SavingsAccount)
class SavingsAccountAdmin(OwnedAdmin):
    prefix = "sav"
    list_display = ("bank", "nickname", "balance", "rate", "owner")
    list_filter = ("bank",)


@admin.register(MutualFund)
class MutualFundAdmin(OwnedAdmin):
    prefix = "mf"
    list_display = ("scheme", "fund_house", "category", "invested", "current_value", "gain", "monthly_sip", "owner")
    list_filter = ("category", "fund_house")
    search_fields = ("scheme", "fund_house")


@admin.register(EPFAccount)
class EPFAccountAdmin(OwnedAdmin):
    prefix = "epf"
    list_display = ("held_at", "balance", "your_monthly", "employer_monthly", "rate", "owner")
    search_fields = ("held_at",)


@admin.register(GoldHolding)
class GoldHoldingAdmin(OwnedAdmin):
    prefix = "gold"
    list_display = ("held_at", "kind", "purity", "grams", "amount_paid", "current_value", "owner")
    list_filter = ("kind", "purity")
    search_fields = ("held_at",)
