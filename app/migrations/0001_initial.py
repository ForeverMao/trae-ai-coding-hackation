from django.db import migrations, models


def seed_notice_options(apps, schema_editor):
    notice_source = apps.get_model("app", "NoticeSource")
    notice_priority = apps.get_model("app", "NoticePriority")
    notice_assignee = apps.get_model("app", "NoticeAssignee")

    for index, name in enumerate(["QQ", "微信", "系统通知", "邮件", "其他"], start=1):
        notice_source.objects.get_or_create(
            name=name,
            defaults={"sort_order": index, "is_enabled": True},
        )

    for index, name in enumerate(["高", "中", "低"], start=1):
        notice_priority.objects.get_or_create(
            name=name,
            defaults={"sort_order": index, "is_enabled": True},
        )

    notice_assignee.objects.get_or_create(
        name="毛少你",
        defaults={"sort_order": 1, "is_enabled": True},
    )


def unseed_notice_options(apps, schema_editor):
    notice_source = apps.get_model("app", "NoticeSource")
    notice_priority = apps.get_model("app", "NoticePriority")
    notice_assignee = apps.get_model("app", "NoticeAssignee")

    notice_source.objects.filter(name__in=["QQ", "微信", "系统通知", "邮件", "其他"]).delete()
    notice_priority.objects.filter(name__in=["高", "中", "低"]).delete()
    notice_assignee.objects.filter(name="毛少你").delete()


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="NoticeSource",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=50, unique=True, verbose_name="名称")),
                ("sort_order", models.PositiveIntegerField(default=0, verbose_name="排序")),
                ("is_enabled", models.BooleanField(default=True, verbose_name="启用")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="创建时间")),
                ("updated_at", models.DateTimeField(auto_now=True, verbose_name="更新时间")),
            ],
            options={
                "verbose_name": "通知来源",
                "verbose_name_plural": "通知来源",
                "ordering": ["sort_order", "id"],
            },
        ),
        migrations.CreateModel(
            name="NoticePriority",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=50, unique=True, verbose_name="名称")),
                ("sort_order", models.PositiveIntegerField(default=0, verbose_name="排序")),
                ("is_enabled", models.BooleanField(default=True, verbose_name="启用")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="创建时间")),
                ("updated_at", models.DateTimeField(auto_now=True, verbose_name="更新时间")),
            ],
            options={
                "verbose_name": "通知优先级",
                "verbose_name_plural": "通知优先级",
                "ordering": ["sort_order", "id"],
            },
        ),
        migrations.CreateModel(
            name="NoticeAssignee",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=50, unique=True, verbose_name="名称")),
                ("sort_order", models.PositiveIntegerField(default=0, verbose_name="排序")),
                ("is_enabled", models.BooleanField(default=True, verbose_name="启用")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="创建时间")),
                ("updated_at", models.DateTimeField(auto_now=True, verbose_name="更新时间")),
            ],
            options={
                "verbose_name": "通知负责人",
                "verbose_name_plural": "通知负责人",
                "ordering": ["sort_order", "id"],
            },
        ),
        migrations.RunPython(seed_notice_options, reverse_code=unseed_notice_options),
    ]
