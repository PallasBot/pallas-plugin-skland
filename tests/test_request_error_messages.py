from __future__ import annotations


def test_request_error_messages_hide_internal_details() -> None:
    from nonebot_plugin_skland.exception import LoginException, RequestException, UnauthorizedException
    from nonebot_plugin_skland.utils.message import format_request_error

    assert format_request_error(RequestException("获取token失败：secret token")) == "暂时无法获取数据，请稍后再试。"
    assert (
        format_request_error(UnauthorizedException("cred失效且账号未保存token"))
        == "账号登录已失效，请重新扫码绑定账号后再试。"
    )
    assert format_request_error(LoginException("接口响应格式异常")) == "账号登录已失效，请重新扫码绑定账号后再试。"
