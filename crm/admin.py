
from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html

from .models import Customer, Lead, CallLog, FollowUp, Document


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):

    list_display = (
        'name',
        'phone',
        'email',
        'upload_document_link',
    )

    def upload_document_link(self, obj):
        url = reverse(
            'upload_document',
            args=[obj.id]
        )
        return format_html(
            '<a class="button" href="{}">Upload Document</a>',
            url
        )

    upload_document_link.short_description = 'Documents'


admin.site.register(Lead)
admin.site.register(CallLog)
admin.site.register(FollowUp)
admin.site.register(Document)
