import uuid
from cryptography.exceptions import InvalidTag
from django import forms
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.db import transaction
from django.http import HttpResponse, HttpResponseNotAllowed
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from .domain import compare, decrypt_payload, encrypt_payload, initial_state
from .models import Offer, Process


class AccountForm(forms.Form):
    alias = forms.RegexField(r"^[a-zA-Z0-9_-]{4,32}$", label="Alias de prueba (sin nombre real)", max_length=32)
    password = forms.CharField(label="Clave local de prueba (mínimo 12 caracteres)", min_length=12, max_length=128,
                               widget=forms.PasswordInput)


class StateForm(forms.Form):
    q1 = forms.TypedChoiceField(label="Ítem técnico 1", choices=[(i, str(i)) for i in range(1, 6)], coerce=int)
    q2 = forms.TypedChoiceField(label="Ítem técnico 2", choices=[(i, str(i)) for i in range(1, 6)], coerce=int)
    q3 = forms.TypedChoiceField(label="Ítem técnico 3", choices=[(i, str(i)) for i in range(1, 6)], coerce=int)
    priority = forms.ChoiceField(label="Prioridad declarada", choices=[("duracion", "Duración"), ("arancel", "Arancel"), ("empleabilidad", "Empleabilidad")])
    offer_a = forms.ModelChoiceField(label="Oferta A", queryset=Offer.objects.order_by("code"), to_field_name="code")
    offer_b = forms.ModelChoiceField(label="Oferta B", queryset=Offer.objects.order_by("code"), to_field_name="code")

    def clean(self):
        values = super().clean()
        if values.get("offer_a") and values.get("offer_b") and values["offer_a"].pk == values["offer_b"].pk:
            raise forms.ValidationError("Elige exactamente dos ofertas distintas.")
        return values


def page(request, context, status=200):
    response = render(request, "page.html", context, status=status)
    response["Cache-Control"] = "no-store"
    response["Content-Security-Policy"] = "default-src 'none'; style-src 'unsafe-inline'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'"
    return response


def home(request):
    if request.user.is_authenticated:
        return redirect("process", process_id=request.user.process.id)
    if request.method not in ("GET", "POST"):
        return HttpResponseNotAllowed(["GET", "POST"])
    form = AccountForm(request.POST if request.method == "POST" else None)
    message = ""
    if request.method == "POST" and form.is_valid():
        alias, password = form.cleaned_data["alias"], form.cleaned_data["password"]
        mode = request.POST.get("mode")
        if mode == "create":
            if User.objects.filter(username=alias).exists():
                form.add_error(None, "Alias ya utilizado; usa otro alias de prueba.")
            else:
                with transaction.atomic():
                    user = User.objects.create_user(username=alias, password=password)
                    pid = uuid.uuid4()
                    Process.objects.create(id=pid, owner=user, encrypted_payload=encrypt_payload(pid, initial_state()))
                login(request, user)
                return redirect("home")
        elif mode == "login":
            user = authenticate(request, username=alias, password=password)
            if user:
                login(request, user)
                return redirect("home")
            form.add_error(None, "Credenciales no válidas.")
        else:
            return HttpResponse("Operación inválida", status=400)
    return page(request, {"form": form, "account": True, "message": message})


def process_view(request, process_id):
    if request.method not in ("GET", "POST"):
        return HttpResponseNotAllowed(["GET", "POST"])
    if not request.user.is_authenticated:
        return HttpResponse("Autenticación requerida", status=401)
    # ID opaco no reemplaza autorización: filtrar siempre por propietario.
    process = get_object_or_404(Process, pk=process_id, owner=request.user)
    try:
        state = decrypt_payload(process)
    except (InvalidTag, ValueError):
        return HttpResponse("Estado no disponible: integridad no verificable.", status=503)
    initial = {**state["responses"], "priority": state["priority"]}
    if len(state["pair"]) == 2:
        initial.update(offer_a=state["pair"][0], offer_b=state["pair"][1])
    form = StateForm(request.POST if request.method == "POST" else None, initial=initial)
    message = ""
    if request.method == "POST":
        if not form.is_valid():
            return page(request, {"form": form, "state": state, "process": process}, status=400)
        data = form.cleaned_data
        state.update(responses={k: data[k] for k in ("q1", "q2", "q3")}, priority=data["priority"],
                     pair=[data["offer_a"].code, data["offer_b"].code],
                     saved=sorted({data["offer_a"].code, data["offer_b"].code}))
        process.encrypted_payload = encrypt_payload(process.id, state)
        process.save(update_fields=["encrypted_payload", "updated_at"])
        return redirect("process", process_id=process.id)
    offers, rows = [], []
    if len(state["pair"]) == 2:
        offers = [Offer.objects.get(code=code) for code in state["pair"]]
        rows = compare(*offers, state["priority"])
    return page(request, {"form": form, "state": state, "process": process, "rows": rows, "offers": offers, "message": message})


@require_POST
def end_session(request):
    logout(request)
    return redirect("home")
