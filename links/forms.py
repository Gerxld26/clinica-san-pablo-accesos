from django import forms
from .models import Link


class LinkForm(forms.ModelForm):
    class Meta:
        model = Link
        fields = [
            "nombre",
            "url",
            "logo",
            "navegador_requerido",
            "categoria",
            "descripcion",
            "orden",
            "activo",
        ]
        widgets = {
            "nombre": forms.TextInput(attrs={"class": "input", "placeholder": "Nombre del acceso"}),
            "url": forms.URLInput(attrs={"class": "input", "placeholder": "https://..."}),
            "logo": forms.ClearableFileInput(attrs={"class": "input-file", "accept": "image/*"}),
            "navegador_requerido": forms.Select(attrs={"class": "input"}),
            "categoria": forms.TextInput(attrs={"class": "input", "placeholder": "Interno, Seguros, Laboratorio"}),
            "descripcion": forms.Textarea(attrs={"class": "input textarea", "rows": 4, "placeholder": "Descripción opcional"}),
            "orden": forms.NumberInput(attrs={"class": "input", "min": "0"}),
            "activo": forms.CheckboxInput(attrs={"class": "checkbox"}),
        }