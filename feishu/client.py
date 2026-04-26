import os
from loguru import logger
import lark_oapi as lark

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass


def build_lark_client(log_level=lark.LogLevel.INFO) -> lark.Client:
    app_id = os.getenv("FEI_SHU_APP_ID")
    app_secret = os.getenv("FEI_SHU_APP_SECRET")
    if not app_id or not app_secret:
        raise ValueError("FEI_SHU_APP_ID / FEI_SHU_APP_SECRET 未配置")
    return (
        lark.Client.builder()
        .app_id(app_id)
        .app_secret(app_secret)
        .log_level(log_level)
        .build()
    )


def document_parent_ids() -> tuple[str, str]:
    document_id = os.getenv("FEI_SHU_DOCUMENT_ID")
    parent_block_id = os.getenv("FEI_SHU_PARENT_BLOCK_ID") 
    if not document_id:
        raise ValueError("FEI_SHU_DOCUMENT_ID 未配置")
    return document_id, parent_block_id
