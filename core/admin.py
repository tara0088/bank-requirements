from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, BloodGroup, Donor, DonationRequest, BloodRequest


@admin.action(description='Approve selected donation requests')
def approve_donation(modeladmin, request, queryset):
    for dr in queryset:
        if dr.status != 'approved':
            dr.status = 'approved'
            dr.blood_group.units += dr.units
            dr.blood_group.save()
            dr.save()


@admin.action(description='Reject selected donation requests')
def reject_donation(modeladmin, request, queryset):
    for dr in queryset:
        dr.status = 'rejected'
        dr.save()


@admin.action(description='Approve selected blood requests')
def approve_blood_request(modeladmin, request, queryset):
    for br in queryset:
        if br.status != 'approved' and br.blood_group.units >= br.units:
            br.status = 'approved'
            br.blood_group.units -= br.units
            br.blood_group.save()
            br.save()


@admin.action(description='Reject selected blood requests')
def reject_blood_request(modeladmin, request, queryset):
    for br in queryset:
        br.status = 'rejected'
        br.save()


class UserAdmin(BaseUserAdmin):
    fieldsets = BaseUserAdmin.fieldsets + ((None, {'fields': ('role',)}),)
    add_fieldsets = BaseUserAdmin.add_fieldsets + ((None, {'fields': ('role',)}),)


@admin.register(BloodGroup)
class BloodGroupAdmin(admin.ModelAdmin):
    list_display = ('name', 'units')


@admin.register(Donor)
class DonorAdmin(admin.ModelAdmin):
    list_display = ('user', 'phone', 'age', 'disease')


@admin.register(DonationRequest)
class DonationRequestAdmin(admin.ModelAdmin):
    list_display = ('donor', 'blood_group', 'units', 'status', 'created_at')
    actions = [approve_donation, reject_donation]


@admin.register(BloodRequest)
class BloodRequestAdmin(admin.ModelAdmin):
    list_display = ('requester', 'blood_group', 'units', 'status', 'created_at')
    actions = [approve_blood_request, reject_blood_request]


admin.site.register(User, UserAdmin)

