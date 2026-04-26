import json

import lark_oapi as lark
from lark_oapi.api.docx.v1 import *

from feishu.client import build_lark_client, document_parent_ids
from loguru import logger


def create_blank_image_block(parent_block_id: str) -> str | None:
    """在指定块下创建空白图片块，返回图片块的 block_id。"""
    client = build_lark_client()
    document_id, _ = document_parent_ids()

    request: CreateDocumentBlockChildrenRequest = (
        CreateDocumentBlockChildrenRequest.builder()
        .document_id(document_id)
        .block_id(parent_block_id)
        .document_revision_id(-1)
        .request_body(
            CreateDocumentBlockChildrenRequestBody.builder()
            .children(
                [
                    Block.builder()
                    .block_type(27)
                    .image(Image.builder().build())
                    .build()
                ]
            )
            .build()
        )
        .build()
    )

    response: CreateDocumentBlockChildrenResponse = (
        client.docx.v1.document_block_children.create(request)
    )

    if not response.success():
        lark.logger.error(
            "client.docx.v1.document_block_children.create failed, code: %s, msg: %s, log_id: %s, resp: \n%s",
            response.code,
            response.msg,
            response.get_log_id(),
            json.dumps(json.loads(response.raw.content), indent=4, ensure_ascii=False),
        )
        return None

    response_data_json = json.loads(response.raw.content)
    # logger.info(json.dumps(response_data_json, indent=4, ensure_ascii=False))
    return response_data_json.get("data", {}).get("children", [{}])[0].get("block_id")


def main(block_id: str):
    return create_blank_image_block(block_id)


if __name__ == "__main__":
    bid = "doxcnFBPBtuDdHfcKHG675JKQzh"
    logger.info(main(bid))
