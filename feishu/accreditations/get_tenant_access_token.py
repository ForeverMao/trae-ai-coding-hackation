import json
from loguru import logger

import lark_oapi as lark
from lark_oapi.api.auth.v3 import *
from dotenv import load_dotenv
import os
load_dotenv()


# SDK 使用说明: https://open.feishu.cn/document/uAjLw4CM/ukTMukTMukTM/server-side-sdk/python--sdk/preparations-before-development
# 以下示例代码默认根据文档示例值填充，如果存在代码问题，请在 API 调试台填上相关必要参数后再复制代码使用
# 复制该 Demo 后, 需要将 "YOUR_APP_ID", "YOUR_APP_SECRET" 替换为自己应用的 APP_ID, APP_SECRET.
def main():
    logger.info("开始获取 tenant_access_token")
    # 创建client
    client = lark.Client.builder() \
        .app_id(os.getenv("FEI_SHU_APP_ID")) \
        .app_secret(os.getenv("FEI_SHU_APP_SECRET")) \
        .log_level(lark.LogLevel.INFO) \
        .build()

    # 构造请求对象
    request: InternalAppAccessTokenRequest = InternalAppAccessTokenRequest.builder() \
        .request_body(InternalAppAccessTokenRequestBody.builder()
            .app_id(os.getenv("FEI_SHU_APP_ID"))
            .app_secret(os.getenv("FEI_SHU_APP_SECRET"))
            .build()) \
        .build()

    # 发起请求
    response: InternalAppAccessTokenResponse = client.auth.v3.app_access_token.internal(request)

    # 处理失败返回
    if not response.success():
        logger.error(
            f"client.auth.v3.app_access_token.internal failed, code: {response.code}, msg: {response.msg}, log_id: {response.get_log_id()}, resp: \n{json.dumps(json.loads(response.raw.content), indent=4, ensure_ascii=False)}")
        return

    # 处理业务结果
    # 不同版本 SDK 的 response 结构可能不同；这里直接打印 HTTP 原始返回体最稳妥
    response_data_json = json.loads(response.raw.content)

    # lark.logger.info(
    #     json.dumps(response_data_json, indent=4, ensure_ascii=False)
    # )
    logger.info(f"获取 tenant_access_token 成功: {response_data_json.get('tenant_access_token')}")

    return response_data_json.get("tenant_access_token")


if __name__ == "__main__":
    logger.info(main())