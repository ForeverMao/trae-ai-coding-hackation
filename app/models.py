from django.db import models


class BaseOption(models.Model):
    name = models.CharField(max_length=50, unique=True, verbose_name="名称")
    sort_order = models.PositiveIntegerField(default=0, verbose_name="排序")
    is_enabled = models.BooleanField(default=True, verbose_name="启用")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    class Meta:
        abstract = True
        ordering = ["sort_order", "id"]

    def __str__(self) -> str:
        return self.name


class NoticeSource(BaseOption):
    class Meta(BaseOption.Meta):
        verbose_name = "通知来源"
        verbose_name_plural = "通知来源"


class NoticePriority(BaseOption):
    class Meta(BaseOption.Meta):
        verbose_name = "通知优先级"
        verbose_name_plural = "通知优先级"


class NoticeAssignee(BaseOption):
    class Meta(BaseOption.Meta):
        verbose_name = "通知负责人"
        verbose_name_plural = "通知负责人"
