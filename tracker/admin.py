import uuid
from django.contrib import admin
from .models import FixedDeposit, SavingsAccount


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
