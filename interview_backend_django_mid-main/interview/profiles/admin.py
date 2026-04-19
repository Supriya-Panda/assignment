from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import UserChangeForm, UserCreationForm

from interview.profiles.models import UserProfile


class UserProfileCreationForm(UserCreationForm):
    class Meta:
        model = UserProfile
        fields = ("email", "username", "first_name", "last_name", "avatar")


class UserProfileChangeForm(UserChangeForm):
    class Meta:
        model = UserProfile
        fields = (
            "email",
            "username",
            "first_name",
            "last_name",
            "avatar",
            "is_active",
            "is_staff",
            "is_admin",
            "is_superuser",
            "groups",
            "user_permissions",
        )


@admin.register(UserProfile)
class UserProfileAdmin(UserAdmin):
    add_form = UserProfileCreationForm
    form = UserProfileChangeForm
    model = UserProfile
    list_display = (
        "email",
        "username",
        "first_name",
        "last_name",
        "is_staff",
        "is_admin",
        "is_superuser",
        "is_active",
    )
    list_filter = ("is_staff", "is_admin", "is_superuser", "is_active")
    search_fields = ("email", "username", "first_name", "last_name")
    ordering = ("email",)
    fieldsets = (
        (None, {"fields": ("email", "username", "password")}),
        ("Personal info", {"fields": ("first_name", "last_name", "avatar")} ),
        (
            "Permissions",
            {
                "fields": (
                    "is_active",
                    "is_staff",
                    "is_admin",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                )
            },
        ),
        ("Important dates", {"fields": ("last_login", "date_joined")} ),
    )
    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": (
                    "email",
                    "username",
                    "password1",
                    "password2",
                    "is_active",
                    "is_staff",
                    "is_admin",
                    "is_superuser",
                ),
            },
        ),
    )
