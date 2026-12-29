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
from .models import FixedDeposit, SavingsAccount

PAGE = Path(__file__).parent / "page" / "index.html"
# model field -> name used by the page
FD = {"bank": "bank", "nickname": "nick", "principal": "p", "rate": "r", "start_date": "start",
      "years": "y", "months": "m", "days": "d", "compounding": "n", "logo": "logo"}
SAV = {"bank": "bank", "nickname": "nick", "balance": "bal", "rate": "r"}
NUMBERS = {"principal", "rate", "balance"}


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
    return JsonResponse({"items": fds + savs})


@login_required
@require_http_methods(["PUT", "DELETE"])
def item(request, uid):
    model, fields = (SavingsAccount, SAV) if uid.startswith("sav") else (FixedDeposit, FD)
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
