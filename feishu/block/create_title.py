import json

import lark_oapi as lark
from lark_oapi.api.docx.v1 import *

from feishu.client import build_lark_client, document_parent_ids
from loguru import logger


def create_title_heading(content: str) -> str | None:
    """在文档中创建三级标题块，返回新建标题的 block_id。"""
    client = build_lark_client()
    document_id, parent_block_id = document_parent_ids()
    candidate_block_ids = []
    if parent_block_id:
        candidate_block_ids.append(parent_block_id)
    if document_id not in candidate_block_ids:
        candidate_block_ids.append(document_id)

    last_error = None
    for block_id in candidate_block_ids:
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
                        .block_type(5)
                        .heading3(
                            Text.builder()
                            .style(
                                TextStyle.builder()
                                .align(1)
                                .folded(False)
                                .build()
                            )
                            .elements(
                                [
                                    TextElement.builder()
                                    .text_run(
                                        TextRun.builder()
                                        .content(content)
                                        .text_element_style(
                                            TextElementStyle.builder()
                                            .bold(False)
                                            .italic(False)
                                            .strikethrough(False)
                                            .underline(False)
                                            .inline_code(False)
                                            .build()
                                        )
                                        .build()
                                    )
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

        if response.success():
            response_data_json = json.loads(response.raw.content)
            return response_data_json.get("data", {}).get("children", [{}])[0].get(
                "block_id"
            )

        last_error = response
        lark.logger.warning(
            "create_title failed on block_id=%s, code=%s, msg=%s, log_id=%s",
            block_id,
            response.code,
            response.msg,
            response.get_log_id(),
        )

    if last_error is not None:
        lark.logger.error(
            "client.docx.v1.document_block_children.create failed, code: %s, msg: %s, log_id: %s, resp: \n%s",
            last_error.code,
            last_error.msg,
            last_error.get_log_id(),
            json.dumps(json.loads(last_error.raw.content), indent=4, ensure_ascii=False),
        )
    return None


def main(content: str):
    return create_title_heading(content)


if __name__ == "__main__":
    test_title = "【】测试任务标题"
    print(main(test_title))
