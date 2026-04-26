import json

import lark_oapi as lark
from lark_oapi.api.docx.v1 import *

from feishu.client import build_lark_client, document_parent_ids
from loguru import logger


def append_todo_block(parent_block_id: str, content: str) -> str | None:
    """在父块下末尾追加待办块（不指定 index，避免挤掉已有子块顺序）。"""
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
                    .block_type(17)
                    .todo(
                        Text.builder()
                        .elements(
                            [
                                TextElement.builder()
                                .text_run(TextRun.builder().content(content).build())
                                .build()
                            ]
                        )
                        .build()
                    )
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
    cid = response_data_json.get("data", {}).get("children", [{}])[0].get("block_id")
    return cid


def main(block_id: str, content: str):
    """兼容旧脚本：在 index 0 插入（可能与图片顺序冲突）。"""
    client = build_lark_client()
    document_id, _ = document_parent_ids()

    request: CreateDocumentBlockChildrenRequest = (
        CreateDocumentBlockChildrenRequest.builder()
        .document_id(document_id)
        .block_id(block_id)
        .document_revision_id(-1)
        .request_body(
            CreateDocumentBlockChildrenRequestBody.builder()
            .children(
                [
                    Block.builder()
                    .block_type(17)
                    .todo(
                        Text.builder()
                        .elements(
                            [
                                TextElement.builder()
                                .text_run(TextRun.builder().content(content).build())
                                .build()
                            ]
                        )
                        .build()
                    )
                    .build()
                ]
            )
            .index(0)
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
    logger.info(json.dumps(response_data_json, indent=4, ensure_ascii=False))
    return response_data_json.get("data", {}).get("children", [{}])[0].get("block_id")


if __name__ == "__main__":
    logger.info(main("doxcnFBPBtuDdHfcKHG675JKQzh", "测试任务"))
