from django.contrib import admin

from .models import NoticeAssignee, NoticePriority, NoticeSource


class BaseOptionAdmin(admin.ModelAdmin):
    list_display = ("name", "sort_order", "is_enabled", "updated_at")
    list_filter = ("is_enabled",)
    search_fields = ("name",)
    ordering = ("sort_order", "id")


@admin.register(NoticeSource)
class NoticeSourceAdmin(BaseOptionAdmin):
    pass


@admin.register(NoticePriority)
class NoticePriorityAdmin(BaseOptionAdmin):
    pass


@admin.register(NoticeAssignee)
class NoticeAssigneeAdmin(BaseOptionAdmin):
    pass
