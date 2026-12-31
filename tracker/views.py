import json
from pathlib import Path
from django.conf import settings
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import redirect, render
from django.core.exceptions import ValidationError
from django.http import Http404, HttpResponse, JsonResponse
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_GET, require_http_methods
from .models import EPFAccount, FixedDeposit, GoldHolding, MutualFund, SavingsAccount

PAGE = Path(__file__).parent / "page" / "index.html"
# model field -> name used by the page
FD = {"bank": "bank", "nickname": "nick", "principal": "p", "rate": "r", "start_date": "start",
      "years": "y", "months": "m", "days": "d", "compounding": "n", "logo": "logo"}
SAV = {"bank": "bank", "nickname": "nick", "balance": "bal", "rate": "r"}
MF = {"fund_house": "bank", "scheme": "name", "category": "cat", "invested": "inv",
      "current_value": "cur", "monthly_sip": "sip"}
EPF = {"held_at": "bank", "balance": "bal", "your_monthly": "emp", "employer_monthly": "er", "rate": "r"}
GOLD = {"held_at": "bank", "kind": "kind", "grams": "grams", "purity": "purity", "amount_paid": "paid",
        "rate_per_gram": "rate"}
NUMBERS = {"your_monthly", "employer_monthly", "grams", "amount_paid", "rate_per_gram", "principal", "rate", "balance", "invested", "current_value", "monthly_sip"}


def signup(request):
    if not settings.ALLOW_SIGNUP:
        raise Http404
    if request.user.is_authenticated:
        return redirect("/")
    form = UserCreationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        login(request, form.save())  # a normal user: no admin access
        return redirect("/")
    return render(request, "tracker/signup.html", {"form": form})


@login_required
@ensure_csrf_cookie
@require_GET
def home(request):
    return HttpResponse(PAGE.read_text(encoding="utf-8"))


def to_json(obj, fields):
    data = {"id": obj.uid}
    for field, key in fields.items():
        value = getattr(obj, field)
        if field in NUMBERS:
            value = float(value)
        elif field == "start_date":
            value = value.isoformat()
        data[key] = value
    return data


@login_required
@require_GET
def items(request):
    fds = [to_json(o, FD) for o in FixedDeposit.objects.filter(owner=request.user)]
    savs = [{**to_json(o, SAV), "type": "sav"} for o in SavingsAccount.objects.filter(owner=request.user)]
    funds = [{**to_json(o, MF), "type": "mf"} for o in MutualFund.objects.filter(owner=request.user)]
    extra = [{**to_json(o, f), "type": t}
             for model, f, t in ((EPFAccount, EPF, "epf"), (GoldHolding, GOLD, "gold"))
             for o in model.objects.filter(owner=request.user)]
    return JsonResponse({"items": fds + savs + funds + extra})


@login_required
@require_http_methods(["PUT", "DELETE"])
def item(request, uid):
    if uid.startswith("sav"):
        model, fields = SavingsAccount, SAV
    elif uid.startswith("mf"):
        model, fields = MutualFund, MF
    elif uid.startswith("epf"):
        model, fields = EPFAccount, EPF
    elif uid.startswith("gold"):
        model, fields = GoldHolding, GOLD
    else:
        model, fields = FixedDeposit, FD
    mine = model.objects.filter(owner=request.user, uid=uid)
    if request.method == "DELETE":
        mine.delete()
        return JsonResponse({"ok": True})
    try:
        data = json.loads(request.body)
        obj = mine.first() or model(owner=request.user, uid=uid)
        for field, key in fields.items():
            setattr(obj, field, data.get(key, ""))
        obj.full_clean()
    except (ValueError, TypeError, AttributeError, ValidationError):
        return JsonResponse({"error": "Invalid data"}, status=400)
    obj.save()
    return JsonResponse({"ok": True})
