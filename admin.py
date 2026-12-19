from django.contrib import admin

from .models import Task


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "status", "priority", "due_date", "is_overdue", "created_at")
    list_filter = ("status", "priority", "due_date")
    search_fields = ("title", "description")
    list_editable = ("status", "priority")
    ordering = ("-created_at",)
    actions = ["mark_as_done"]

    @admin.action(description="Tanlangan vazifalarni «Bajarildi» deb belgilash")
    def mark_as_done(self, request, queryset):
        updated = queryset.update(status=Task.Status.DONE)
        self.message_user(request, f"{updated} ta vazifa bajarilgan deb belgilandi.")
