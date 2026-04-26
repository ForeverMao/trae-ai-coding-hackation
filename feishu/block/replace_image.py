import json

import lark_oapi as lark
from lark_oapi.api.docx.v1 import *

from feishu.client import build_lark_client, document_parent_ids
from loguru import logger


def replace_docx_image(block_id: str, file_token: str) -> bool:
    """将文档中的图片块替换为已上传的 file_token。"""
    client = build_lark_client()
    document_id, _ = document_parent_ids()

    request: PatchDocumentBlockRequest = (
        PatchDocumentBlockRequest.builder()
        .document_id(document_id)
        .block_id(block_id)
        .document_revision_id(-1)
        .request_body(
            UpdateBlockRequest.builder()
            .replace_image(
                ReplaceImageRequest.builder()
                .token(file_token)
                .align(1)
                .build()
            )
            .build()
        )
        .build()
    )

    response: PatchDocumentBlockResponse = client.docx.v1.document_block.patch(request)

    if not response.success():
        lark.logger.error(
            "client.docx.v1.document_block.patch failed, code: %s, msg: %s, log_id: %s, resp: \n%s",
            response.code,
            response.msg,
            response.get_log_id(),
            json.dumps(json.loads(response.raw.content), indent=4, ensure_ascii=False),
        )
        return False

    response_data_json = json.loads(response.raw.content)
    # logger.info(json.dumps(response_data_json, indent=4, ensure_ascii=False))
    return True


def main(block_id: str, token: str):
    return replace_docx_image(block_id, token)


if __name__ == "__main__":
    replace_docx_image("doxcnDgEBFIZTo7gyCePGIHkIyd", "SfegbSSszomy1lxgTtlceRiqnDf")
