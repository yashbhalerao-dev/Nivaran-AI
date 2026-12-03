from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib.auth.admin import UserAdmin
from django.forms.models import BaseInlineFormSet

from .models import Profile

User = get_user_model()


class ProfileInlineFormSet(BaseInlineFormSet):
    def save_new(self, form, commit=True):
        """Update the profile created by the post-save signal instead of inserting a duplicate."""
        setattr(form.instance, self.fk.name, self.instance)
        existing = Profile.objects.filter(user=self.instance).first()
        if existing is not None:
            for name, value in form.cleaned_data.items():
                if name in {"user", "id"}:
                    continue
                if hasattr(existing, name):
                    setattr(existing, name, value)
            if commit:
                existing.save()
            return existing
        return super().save_new(form, commit=commit)


class ProfileInline(admin.StackedInline):
    model = Profile
    formset = ProfileInlineFormSet
    can_delete = False


class NivaranUserAdmin(UserAdmin):
    inlines = [ProfileInline]
    list_display = ("username", "email", "first_name", "is_active", "is_staff")


admin.site.unregister(User)
admin.site.register(User, NivaranUserAdmin)
