import json
import os
import tempfile
from datetime import datetime

from django.http import JsonResponse, StreamingHttpResponse
from django.shortcuts import render
from django.views.decorators.http import require_http_methods
from PIL import Image

from feishu.block.create_blank_image import create_blank_image_block
from feishu.block.create_summary import append_summary_block
from feishu.block.create_title import create_title_heading
from feishu.block.create_todo import append_todo_block
from feishu.block.replace_image import replace_docx_image
from feishu.block.upload_image import upload_docx_image

from .llm_service import extract_notice_fields
from .models import NoticeAssignee, NoticePriority, NoticeSource


def _save_uploaded_to_temp_file(uploaded_file) -> str:
    """写入系统临时文件，返回临时文件路径。"""
    suffix = os.path.splitext(getattr(uploaded_file, "name", ""))[1] or ".jpg"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        if hasattr(uploaded_file, "seek"):
            uploaded_file.seek(0)
        for chunk in uploaded_file.chunks():
            tmp.write(chunk)
        temp_path = tmp.name
    if hasattr(uploaded_file, "seek"):
        uploaded_file.seek(0)
    return temp_path


def _resize_image_to_width(image_path: str, target_width: int = 500) -> None:
    """将图片调整为固定宽度，按比例缩放高度。"""
    with Image.open(image_path) as image:
        width, height = image.size
        if width <= 0 or height <= 0:
            raise ValueError("图片尺寸无效，无法缩放。")

        target_height = max(1, round(height * target_width / width))
        resized = image.resize((target_width, target_height), Image.Resampling.LANCZOS)

        save_kwargs = {}
        if image.format:
            save_kwargs["format"] = image.format
        resized.save(image_path, **save_kwargs)


def _normalize_extracted_date(extracted: dict[str, str]) -> dict[str, str]:
    """
    日期为 0000 或非法值时，回填当天 MMDD（例如 0326）。
    """
    date_mmdd = str(extracted.get("date_mmdd", "")).strip()
    if len(date_mmdd) != 4 or not date_mmdd.isdigit() or date_mmdd == "0000":
        extracted["date_mmdd"] = datetime.now().strftime("%m%d")
    return extracted


def _ndline(obj: dict) -> bytes:
    return (json.dumps(obj, ensure_ascii=False) + "\n").encode("utf-8")


def _resolve_assignee(request) -> str:
    assignee_select = request.POST.get("assignee_select", "").strip()
    assignee_input = request.POST.get("assignee_input", "").strip()
    return assignee_input or assignee_select or "未指定"


def _extract_notice_preview(uploaded_image) -> dict[str, str]:
    temp_image_path = _save_uploaded_to_temp_file(uploaded_image)
    try:
        _resize_image_to_width(temp_image_path, target_width=500)
        extracted = extract_notice_fields(temp_image_path)
        return _normalize_extracted_date(extracted)
    finally:
        if os.path.exists(temp_image_path):
            os.remove(temp_image_path)


def _validated_confirmed_fields(request) -> dict[str, str]:
    extracted = {
        "date_mmdd": request.POST.get("date_mmdd", "").strip(),
        "topic": request.POST.get("topic", "").strip(),
        "summary": request.POST.get("summary", "").strip(),
    }
    extracted = _normalize_extracted_date(extracted)
    if not extracted["topic"]:
        raise ValueError("请先确认主题后再写入飞书。")
    if not extracted["summary"]:
        raise ValueError("请先确认摘要后再写入飞书。")
    return extracted


def _stream_sync_to_feishu(request):
    uploaded_image = request.FILES.get("image")
    source = request.POST.get("source", "QQ")
    priority = request.POST.get("priority", "中")
    assignee = _resolve_assignee(request)
    temp_image_path = None

    if not uploaded_image:
        yield _ndline({"type": "error", "message": "请先上传通知截图。"})
        return

    try:
        extracted = _validated_confirmed_fields(request)
        temp_image_path = _save_uploaded_to_temp_file(uploaded_image)
        _resize_image_to_width(temp_image_path, target_width=500)

        title_heading = f"【 】{extracted['date_mmdd']} {extracted['topic']}"
        todo_line = extracted["topic"]

        yield _ndline(
            {
                "type": "progress",
                "step": 1,
                "total": 7,
                "message": "步骤 1/7：已确认抽取结果，开始写入飞书…",
            }
        )

        yield _ndline(
            {
                "type": "progress",
                "step": 2,
                "total": 7,
                "message": "步骤 2/7：飞书 create_title（创建标题块）…",
            }
        )
        title_block_id = create_title_heading(title_heading)
        if not title_block_id:
            raise RuntimeError("create_title 失败，未返回 block_id")
        yield _ndline(
            {
                "type": "progress",
                "step": 2,
                "total": 7,
                "message": "步骤 2/7：已创建标题块。",
                "feishu_ids": {"title_block_id": title_block_id},
            }
        )

        yield _ndline(
            {
                "type": "progress",
                "step": 3,
                "total": 7,
                "message": "步骤 3/7：飞书 create_todo（创建待办）…",
            }
        )
        todo_block_id = append_todo_block(title_block_id, todo_line)
        if not todo_block_id:
            raise RuntimeError("create_todo 失败")
        yield _ndline(
            {
                "type": "progress",
                "step": 3,
                "total": 7,
                "message": "步骤 3/7：已创建待办块。",
                "feishu_ids": {
                    "title_block_id": title_block_id,
                    "todo_block_id": todo_block_id,
                },
            }
        )

        yield _ndline(
            {
                "type": "progress",
                "step": 4,
                "total": 7,
                "message": "步骤 4/7：飞书摘要（插入到 todo 和 image 之间）…",
            }
        )
        summary_block_id = append_summary_block(
            title_block_id, f"摘要：{extracted['summary']}"
        )
        if not summary_block_id:
            raise RuntimeError("create_summary 失败")
        yield _ndline(
            {
                "type": "progress",
                "step": 4,
                "total": 7,
                "message": "步骤 4/7：已创建摘要块。",
                "feishu_ids": {
                    "title_block_id": title_block_id,
                    "todo_block_id": todo_block_id,
                    "summary_block_id": summary_block_id,
                },
            }
        )

        yield _ndline(
            {
                "type": "progress",
                "step": 5,
                "total": 7,
                "message": "步骤 5/7：插入来源、优先级和负责人块…",
            }
        )
        meta_block_id = append_summary_block(
            title_block_id,
            f"来源：{source}；优先级：{priority}；负责人：{assignee}",
        )
        if not meta_block_id:
            raise RuntimeError("create_meta 失败")
        yield _ndline(
            {
                "type": "progress",
                "step": 5,
                "total": 7,
                "message": "步骤 5/7：已创建来源、优先级和负责人块。",
                "feishu_ids": {
                    "title_block_id": title_block_id,
                    "todo_block_id": todo_block_id,
                    "summary_block_id": summary_block_id,
                    "meta_block_id": meta_block_id,
                },
            }
        )

        yield _ndline(
            {
                "type": "progress",
                "step": 6,
                "total": 7,
                "message": "步骤 6/7：飞书图片（创建空白块、上传、替换）…",
            }
        )
        image_block_id = create_blank_image_block(title_block_id)
        if not image_block_id:
            raise RuntimeError("创建飞书图片块失败")

        file_token = upload_docx_image(temp_image_path, image_block_id)
        if not file_token:
            raise RuntimeError("飞书上传图片失败")

        if not replace_docx_image(image_block_id, file_token):
            raise RuntimeError("飞书替换图片失败")
        yield _ndline(
            {
                "type": "progress",
                "step": 6,
                "total": 7,
                "message": "步骤 6/7：图片已完成上传并替换。",
                "feishu_ids": {
                    "title_block_id": title_block_id,
                    "todo_block_id": todo_block_id,
                    "summary_block_id": summary_block_id,
                    "meta_block_id": meta_block_id,
                    "image_block_id": image_block_id,
                },
            }
        )

        yield _ndline(
            {
                "type": "progress",
                "step": 7,
                "total": 7,
                "message": "步骤 7/7：已完成全部同步。",
            }
        )

        yield _ndline(
            {
                "type": "done",
                "extracted": extracted,
                "feishu": {
                    "title_block_id": title_block_id,
                    "image_block_id": image_block_id,
                    "todo_block_id": todo_block_id,
                    "summary_block_id": summary_block_id,
                    "meta_block_id": meta_block_id,
                    "file_token": file_token,
                },
            }
        )
    except Exception as exc:
        yield _ndline({"type": "error", "message": str(exc)})
    finally:
        if temp_image_path and os.path.exists(temp_image_path):
            os.remove(temp_image_path)


@require_http_methods(["POST"])
def extract_notice_preview(request):
    uploaded_image = request.FILES.get("image")
    if not uploaded_image:
        return JsonResponse(
            {"ok": False, "message": "请先上传通知截图。"},
            status=400,
        )

    try:
        extracted = _extract_notice_preview(uploaded_image)
    except Exception as exc:
        return JsonResponse(
            {"ok": False, "message": str(exc)},
            status=500,
        )

    return JsonResponse(
        {
            "ok": True,
            "message": "已完成抽取，请确认后再写入飞书。",
            "extracted": extracted,
        }
    )


@require_http_methods(["POST"])
def process_notice_stream(request):
    resp = StreamingHttpResponse(
        _stream_sync_to_feishu(request),
        content_type="application/x-ndjson; charset=utf-8",
    )
    resp["Cache-Control"] = "no-store"
    return resp


def index(request):
    context = {
        "sources": list(
            NoticeSource.objects.filter(is_enabled=True).values_list("name", flat=True)
        ),
        "priorities": list(
            NoticePriority.objects.filter(is_enabled=True).values_list("name", flat=True)
        ),
        "assignees": list(
            NoticeAssignee.objects.filter(is_enabled=True).values_list("name", flat=True)
        ),
    }
    return render(request, "index.html", context)
