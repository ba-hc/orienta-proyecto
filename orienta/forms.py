from django import forms
from django.contrib.auth.password_validation import validate_password
from .domain import DIMENSIONS, ITEMS
from .models import Offer
from .riasec import DIMENSION_LABELS, ITEM_DIMENSIONS, SCALE_LABELS, load_official_items


class AccountForm(forms.Form):
    alias = forms.RegexField(
        r"^[a-zA-Z0-9_-]{4,32}$",
        label="Alias",
        max_length=32,
        help_text="Usa un alias de prueba, sin nombre ni RUT.",
    )
    password = forms.CharField(
        label="Contraseña",
        min_length=12,
        max_length=128,
        widget=forms.PasswordInput(attrs={"autocomplete": "current-password"}),
    )

    age_band = forms.ChoiceField(
        label="Tu edad (solo para crear un proceso nuevo)",
        required=False,
        choices=[
            ("", "Selecciona un tramo"),
            ("18+", "18 años o más"),
            ("14-17", "Entre 14 y 17 años"),
            ("<14", "Menos de 14 años"),
        ],
        help_text="No pedimos tu fecha de nacimiento. El tramo define qué autorización se necesita.",
    )
    accept_privacy = forms.BooleanField(
        label="Leí el aviso de privacidad y acepto que Orienta trate mis respuestas para esta exploración",
        required=False,
    )

    def clean_password(self):
        value = self.cleaned_data["password"]
        if self.data.get("mode") == "create":
            validate_password(value)
        return value

    def clean(self):
        cleaned = super().clean()
        if self.data.get("mode") == "create":
            band = cleaned.get("age_band")
            if not band:
                self.add_error("age_band", "Indica tu tramo de edad para crear un proceso.")
            elif band == "<14":
                self.add_error(
                    "age_band",
                    "Si tienes menos de 14 años, tu establecimiento debe invitarte con la "
                    "autorización de tu apoderado o apoderada.",
                )
            if not cleaned.get("accept_privacy"):
                self.add_error(
                    "accept_privacy", "Debes aceptar el aviso de privacidad para crear un proceso."
                )
        return cleaned


class TOTPForm(forms.Form):
    code = forms.RegexField(
        r"^\s*\d{3}\s?\d{3}\s*$",
        label="Código de 6 dígitos de tu aplicación autenticadora",
        max_length=8,
        widget=forms.TextInput(attrs={"autocomplete": "one-time-code", "inputmode": "numeric"}),
    )


class InterestForm(forms.Form):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for number, _label, text in ITEMS:
            self.fields[f"q{number}"] = forms.TypedChoiceField(
                label=text,
                choices=[
                    ("", "Selecciona una respuesta"),
                    *[
                        (i, f"{i} · {label}")
                        for i, label in enumerate(
                            ["Nada", "Poco", "Algo", "Bastante", "Mucho"], start=1
                        )
                    ],
                ],
                coerce=int,
            )


class RiasecInterestForm(forms.Form):
    def __init__(self, *args, items=None, allow_partial=False, **kwargs):
        super().__init__(*args, **kwargs)
        self.allow_partial = allow_partial
        official_items = items if items is not None else load_official_items()
        choices = [
            ("", "Sin responder"),
            *[(val, f"{val} · {SCALE_LABELS[val]}") for val in range(5)],
        ]
        for item in official_items:
            item_id = int(item["id"])
            dim_code = item.get("dimension") or ITEM_DIMENSIONS[item_id]
            dim_name = DIMENSION_LABELS.get(dim_code, dim_code)
            field_name = f"item_{item_id}"
            self.fields[field_name] = forms.TypedChoiceField(
                label=f"{item_id}. {item['text']}",
                help_text=f"Dimensión {dim_name} ({dim_code}) · Escala 0 a 4",
                choices=choices,
                coerce=int,
                empty_value=None,
                required=not allow_partial,
                widget=forms.Select(
                    attrs={"aria-label": f"Ítem {item_id} ({dim_name}): {item['text']}"}
                ),
            )


class PriorityForm(forms.Form):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for key, label in [("ubicacion", "Ubicación"), *DIMENSIONS]:
            self.fields[key] = forms.TypedChoiceField(
                label=label,
                choices=[("", "Sin definir"), (1, "Baja"), (2, "Media"), (3, "Alta")],
                coerce=int,
                empty_value=None,
                required=False,
            )


class PairForm(forms.Form):
    offer_a = forms.ModelChoiceField(
        queryset=Offer.objects.filter(active=True).select_related("career", "campus"),
        label="Primera oferta",
    )
    offer_b = forms.ModelChoiceField(
        queryset=Offer.objects.filter(active=True).select_related("career", "campus"),
        label="Segunda oferta",
    )

    def clean(self):
        values = super().clean()
        if (
            values.get("offer_a")
            and values.get("offer_b")
            and values["offer_a"].pk == values["offer_b"].pk
        ):
            raise forms.ValidationError("Elige exactamente dos ofertas distintas.")
        return values
