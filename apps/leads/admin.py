from django.contrib import admin

from .models import Consent, Lead, Partner, PartnerInquiry


@admin.register(Partner)
class PartnerAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "status", "created_at")
    list_filter = ("status",)
    search_fields = ("name", "code", "contact_name")
    prepopulated_fields = {"code": ("name",)}


@admin.register(Lead)
class LeadAdmin(admin.ModelAdmin):
    list_display = ("company", "name", "partner", "status", "created_at")
    list_filter = ("status", "partner", "source", "created_at")
    search_fields = ("company", "email")


@admin.register(PartnerInquiry)
class PartnerInquiryAdmin(admin.ModelAdmin):
    list_display = ("firm_name", "contact_name", "num_clients", "status", "created_at")
    list_filter = ("status",)


@admin.register(Consent)
class ConsentAdmin(admin.ModelAdmin):
    list_display = ("purpose", "granted", "policy_version", "lead", "inquiry", "created_at")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False
