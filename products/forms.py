"""
Forms for the product entry page.

IMPORTANT: Tailwind class names live in this file (widget attrs), so your
tailwind.config.js `content` list must include Python files, e.g.
    content: ["./**/templates/**/*.html", "./**/forms.py"]
otherwise the classes get purged from the CSS build.
"""
from django import forms
from django.core.exceptions import ValidationError

from .models import HSN, Company, Product, Type

MAX_IMAGE_BYTES = 2 * 1024 * 1024  # 2 MB
ALLOWED_IMAGE_FORMATS = {"JPEG", "PNG", "WEBP"}

# ---- Tailwind recipes (STYLE_GUIDE: 4px grid, no half steps) ----
FOCUS = "focus-visible:outline-none focus-visible:ring-4 focus-visible:ring-amber-500/50"
INPUT = (
    "h-12 w-full rounded-xl border border-slate-200 bg-slate-50 px-4 text-base "
    "text-slate-900 placeholder:text-slate-500 focus-visible:bg-white "
    "aria-invalid:border-red-600 " + FOCUS
)
CHECKBOX = "h-6 w-6 shrink-0 cursor-pointer accent-amber-500 " + FOCUS
FILE_INPUT = "sr-only"


# ---- Helpers ----
def clean_label(value, min_length=1):
    """Collapse whitespace and make sure the text has real content."""
    value = " ".join((value or "").split())
    if len(value) < min_length:
        raise ValidationError(f"Enter at least {min_length} characters.")
    if not any(ch.isalnum() for ch in value):
        raise ValidationError("Use letters or numbers, not only symbols.")
    return value


class StyledFormMixin:
    """Wires help text and error messages to inputs for screen readers."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if field.help_text:
                field.widget.attrs["aria-describedby"] = f"{self[name].auto_id}_help"

    def full_clean(self):
        super().full_clean()
        for name in self._errors:
            if name not in self.fields:  # non-field errors
                continue
            attrs = self.fields[name].widget.attrs
            error_id = f"{self[name].auto_id}_error"
            current = attrs.get("aria-describedby", "")
            if error_id not in current.split():
                attrs["aria-describedby"] = f"{current} {error_id}".strip()
            attrs["aria-invalid"] = "true"


class UniqueNameMixin:
    """Case-insensitive unique `name` check for Company and Type."""

    def clean_name(self):
        name = clean_label(self.cleaned_data["name"], min_length=2)
        qs = self._meta.model.objects.filter(name__iexact=name)
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            kind = self._meta.model._meta.verbose_name
            raise ValidationError(f"A {kind} named '{name}' already exists.")
        return name


# ---- Quick-add forms (used inside the popups) ----
class CompanyForm(UniqueNameMixin, StyledFormMixin, forms.ModelForm):
    class Meta:
        model = Company
        fields = ["name"]
        labels = {"name": "Company name"}
        error_messages = {"name": {"required": "Enter the company name."}}
        widgets = {
            "name": forms.TextInput(attrs={
                "class": INPUT,
                "placeholder": "e.g. Dabar",
                "autocomplete": "off",
                "autocapitalize": "words",
            }),
        }


class TypeForm(UniqueNameMixin, StyledFormMixin, forms.ModelForm):
    class Meta:
        model = Type
        fields = ["name"]
        labels = {"name": "Type name"}
        error_messages = {"name": {"required": "Enter the type name."}}
        widgets = {
            "name": forms.TextInput(attrs={
                "class": INPUT,
                "placeholder": "e.g. Tablets",
                "autocomplete": "off",
                "autocapitalize": "words",
            }),
        }


class HSNForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = HSN
        fields = ["number", "gst"]
        labels = {"number": "HSN code", "gst": "GST rate"}
        help_texts = {"number": "Enter 4 to 8 digits."}
        error_messages = {
            "number": {
                "required": "Enter the HSN code.",
                "invalid": "Enter digits only.",
                "unique": "This HSN code already exists.",
            },
            "gst": {"required": "Select a GST rate."},
        }
        widgets = {
            "number": forms.NumberInput(attrs={
                "class": INPUT,
                "placeholder": "e.g. 3004",
                "inputmode": "numeric",
                "min": "1000",
                "max": "99999999",
                "autocomplete": "off",
            }),
            "gst": forms.Select(attrs={"class": INPUT}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["gst"].choices = [(value, f"{value}%") for value, _ in HSN.GST_CHOICES]

    def clean_number(self):
        number = self.cleaned_data["number"]
        if not 1000 <= number <= 99999999:
            raise ValidationError("HSN code must be 4 to 8 digits.")
        return number


# ---- Main product form ----
class ProductForm(StyledFormMixin, forms.ModelForm):
    # Not a Product column: saved separately as Image(is_primary=True) in the view.
    image = forms.ImageField(
        required=False,
        label="Product image",
        help_text="JPG, PNG or WebP, up to 2 MB. Square images (400×400) look best.",
        widget=forms.FileInput(attrs={
            "class": FILE_INPUT,
            "accept": "image/png,image/jpeg,image/webp",
            "data-image-input": "",
        }),
    )

    class Meta:
        model = Product
        fields = ["name", "packing", "units", "company", "type", "hsn", "is_available"]
        labels = {
            "name": "Product name",
            "packing": "Packing",
            "units": "Units",
            "company": "Company",
            "type": "Type",
            "hsn": "HSN code",
            "is_available": "Available for ordering",
        }
        help_texts = {
            "packing": "For example 10x10 or 15 tablets.",
            "units": "Selling unit, for example Strip or Box.",
            "is_available": "Turn off to hide this product from ordering.",
        }
        error_messages = {
            "name": {"required": "Enter the product name."},
            "packing": {"required": "Enter the packing."},
            "units": {"required": "Enter the units."},
            "company": {"required": "Select a company."},
            "type": {"required": "Select a type."},
            "hsn": {"required": "Select an HSN code."},
        }
        widgets = {
            "name": forms.TextInput(attrs={
                "class": INPUT,
                "placeholder": "e.g. Dolo 650",
                "autocomplete": "off",
                "autocapitalize": "words",
            }),
            "packing": forms.TextInput(attrs={
                "class": INPUT,
                "placeholder": "e.g. 10x15",
                "autocomplete": "off",
            }),
            "units": forms.TextInput(attrs={
                "class": INPUT,
                "placeholder": "e.g. Strip",
                "autocomplete": "off",
                "list": "units-list",
            }),
            "company": forms.Select(attrs={"class": INPUT}),
            "type": forms.Select(attrs={"class": INPUT}),
            "hsn": forms.Select(attrs={"class": INPUT}),
            "is_available": forms.CheckboxInput(attrs={"class": CHECKBOX}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["company"].queryset = Company.objects.order_by("name")
        self.fields["company"].empty_label = "Select company"
        self.fields["type"].queryset = Type.objects.order_by("name")
        self.fields["type"].empty_label = "Select type"
        self.fields["hsn"].queryset = HSN.objects.order_by("number")
        self.fields["hsn"].empty_label = "Select HSN code"
        self.fields["hsn"].label_from_instance = lambda obj: f"{obj.number} (GST {obj.gst}%)"

    def clean_name(self):
        return clean_label(self.cleaned_data["name"], min_length=2)

    def clean_packing(self):
        return clean_label(self.cleaned_data["packing"])

    def clean_units(self):
        return clean_label(self.cleaned_data["units"])

    def clean_image(self):
        image = self.cleaned_data.get("image")
        if not image:
            return image
        if image.size > MAX_IMAGE_BYTES:
            raise ValidationError("Image is too large. Upload a file under 2 MB.")
        fmt = getattr(getattr(image, "image", None), "format", None)
        if fmt and fmt not in ALLOWED_IMAGE_FORMATS:
            raise ValidationError("Upload a JPG, PNG or WebP image.")
        return image

    def clean(self):
        cleaned = super().clean()
        name, packing, company = (cleaned.get(k) for k in ("name", "packing", "company"))
        if name and packing and company:
            qs = Product.objects.filter(
                name__iexact=name, packing__iexact=packing, company=company
            )
            if self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                self.add_error(
                    "name",
                    "This product (same name, packing and company) already exists.",
                )
        return cleaned