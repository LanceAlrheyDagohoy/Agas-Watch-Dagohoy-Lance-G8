
from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import User
from monitoring.models import Barangay, Zone, WaterReport


# =========================================
# REGISTRATION FORM
# =========================================

class RegistrationForm(UserCreationForm):

    full_name = forms.CharField(
        max_length=150,
        required=True,
        strip=True,
    )

    email = forms.EmailField(
        required=True,
    )

    class Meta:
        model = User
        fields = (
            "full_name",
            "username",
            "email",
            "password1",
            "password2",
        )

    def clean_full_name(self):
        full_name = self.cleaned_data["full_name"].strip()

        if not full_name:
            raise forms.ValidationError(
                "Please enter your full name."
            )

        return full_name

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()

        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                "An account with this email already exists."
            )

        return email

    def save(self, commit=True):
        user = super().save(commit=False)

        user.full_name = self.cleaned_data["full_name"].strip()
        user.email = self.cleaned_data["email"]
        user.role = User.Role.RESIDENT

        if commit:
            user.save()

        return user


# =========================================
# PROFILE FORM
# =========================================

class ProfileForm(forms.ModelForm):

    class Meta:
        model = User
        fields = (
            "full_name",
            "email",
            "contact_number",
        )

        widgets = {
            "full_name": forms.TextInput(
                attrs={
                    "placeholder": "Your full name",
                }
            ),

            "email": forms.EmailInput(
                attrs={
                    "placeholder": "you@example.com",
                }
            ),

            "contact_number": forms.TextInput(
                attrs={
                    "placeholder": "09XXXXXXXXX",
                }
            ),
        }

    def clean_full_name(self):
        full_name = self.cleaned_data["full_name"].strip()

        if not full_name:
            raise forms.ValidationError(
                "Full name cannot be empty."
            )

        return full_name

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()

        duplicate = User.objects.filter(
            email__iexact=email
        ).exclude(
            pk=self.instance.pk
        )

        if duplicate.exists():
            raise forms.ValidationError(
                "That email address is already used by another account."
            )

        return email

    def clean_contact_number(self):
        contact_number = self.cleaned_data.get(
            "contact_number", ""
        ).strip()

        return contact_number


# =========================================
# ZONE SELECTION WIDGET
# =========================================

class ZoneSelectWidget(forms.Select):

    def create_option(
        self,
        name,
        value,
        label,
        selected,
        index,
        subindex=None,
        attrs=None,
    ):
        option = super().create_option(
            name,
            value,
            label,
            selected,
            index,
            subindex=subindex,
            attrs=attrs,
        )

        if value:
            zone = getattr(value, "instance", None)

            if zone:
                option["attrs"]["data-barangay"] = str(
                    zone.barangay_id
                )

        return option


# =========================================
# ZONE SELECTION FORM
# =========================================

class ZoneSelectionForm(forms.Form):

    barangay = forms.ModelChoiceField(
        queryset=Barangay.objects.filter(
            zones__is_active=True
        ).distinct(),
        empty_label="Select your Barangay",
        required=True,
    )

    zone = forms.ModelChoiceField(
        queryset=Zone.objects.filter(
            is_active=True
        ).select_related("barangay"),
        empty_label="Select your Zone",
        required=True,
        widget=ZoneSelectWidget(),
    )

    def __init__(self, *args, user=None, **kwargs):
        self.user = user

        super().__init__(*args, **kwargs)

        if user and user.selected_zone_id:
            self.initial.setdefault(
                "barangay",
                user.selected_zone.barangay_id,
            )

            self.initial.setdefault(
                "zone",
                user.selected_zone_id,
            )

        self.fields["barangay"].widget.attrs.update({
            "id": "id_barangay",
        })

        self.fields["zone"].widget.attrs.update({
            "id": "id_zone",
        })

    def clean(self):
        cleaned_data = super().clean()

        barangay = cleaned_data.get("barangay")
        zone = cleaned_data.get("zone")

        if barangay and zone:
            if zone.barangay_id != barangay.id:
                self.add_error(
                    "zone",
                    "Please select a zone belonging to your chosen Barangay.",
                )

        return cleaned_data

    def save(self):
        if not self.user:
            raise ValueError(
                "A user is required to save the selected zone."
            )

        if not self.is_valid():
            raise ValueError(
                "Cannot save an invalid zone selection."
            )

        self.user.selected_zone = self.cleaned_data["zone"]

        self.user.save(
            update_fields=["selected_zone"]
        )

        return self.user


# =========================================
# WATER REPORT FORM
# =========================================

class WaterReportForm(forms.ModelForm):

    status = forms.ChoiceField(
        choices=WaterReport.Status.choices,
        widget=forms.RadioSelect(),
        label="Current Water Supply Status",
        required=True,
    )

    remarks = forms.CharField(
        required=False,
        max_length=500,
        strip=True,
        widget=forms.Textarea(
            attrs={
                "placeholder": (
                    "Describe your current water supply situation "
                    "(optional)"
                ),
                "rows": 3,
            }
        ),
        label="Additional Remarks (Optional)",
    )

    class Meta:
        model = WaterReport
        fields = (
            "status",
            "remarks",
        )

    def clean_remarks(self):
        remarks = self.cleaned_data.get("remarks", "").strip()

        return remarks
