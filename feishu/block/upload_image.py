import json
import os

import lark_oapi as lark
from lark_oapi.api.drive.v1 import *

from feishu.client import build_lark_client
from loguru import logger


def upload_docx_image(file_path: str, image_block_id: str) -> str | None:
    """按文件路径上传到文档图片块（parent_node 为图片 block_id），返回 file_token。"""
    client = build_lark_client()
    file_path = os.path.abspath(file_path)
    file_name = os.path.basename(file_path)
    size = os.path.getsize(file_path)

    with open(file_path, "rb") as file_obj:
        request: UploadAllMediaRequest = (
            UploadAllMediaRequest.builder()
            .request_body(
                UploadAllMediaRequestBody.builder()
                .file_name(file_name)
                .parent_type("docx_image")
                .parent_node(image_block_id)
                .size(size)
                .file(file_obj)
                .build()
            )
            .build()
        )
        response: UploadAllMediaResponse = client.drive.v1.media.upload_all(request)

    if not response.success():
        lark.logger.error(
            "client.drive.v1.media.upload_all failed, code: %s, msg: %s, log_id: %s, resp: \n%s",
            response.code,
            response.msg,
            response.get_log_id(),
            json.dumps(json.loads(response.raw.content), indent=4, ensure_ascii=False),
        )
        return None

    response_data_json = json.loads(response.raw.content)
    # logger.info(json.dumps(response_data_json, indent=4, ensure_ascii=False))
    return response_data_json.get("data", {}).get("file_token")


def main(parent_node: str):
    # 兼容旧 __main__：需自行保证路径存在
    demo = "uploads/20260326_104714_048691a8.png"
    return upload_docx_image(demo, parent_node)


if __name__ == "__main__":
    parent = "doxcnDgEBFIZTo7gyCePGIHkIyd"
    main(parent)
