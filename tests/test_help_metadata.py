import ast
from pathlib import Path


ROOT = Path(__file__).parents[1]


def _extra_data() -> dict:
    tree = ast.parse((ROOT / "nonebot_plugin_skland" / "extras.py").read_text())
    assignment = next(node for node in tree.body if isinstance(node, ast.Assign))
    return ast.literal_eval(assignment.value)


def _metadata_extra() -> dict:
    tree = ast.parse((ROOT / "nonebot_plugin_skland" / "__init__.py").read_text())
    call = next(
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "PluginMetadata"
    )
    value = next(keyword.value for keyword in call.keywords if keyword.arg == "extra")
    extra = {}
    for key, item in zip(value.keys, value.values):
        if not isinstance(key, ast.Constant) or not isinstance(key.value, str):
            raise TypeError("PluginMetadata.extra 含动态键")
        if key.value in {"menu_data", "pmn"}:
            continue
        extra[key.value] = ast.literal_eval(item)
    extra.update(_extra_data())
    return extra


def _menu_data() -> list[dict]:
    return _extra_data()["menu_data"]


def test_plugin_defaults_to_tool_help_group() -> None:
    assert _metadata_extra()["help_tag"] == "tool"


def test_group_command_prefixes_cover_public_shortcuts_only() -> None:
    assert _metadata_extra()["command_prefixes"] == [
        "skland",
        "sk",
        "扫码绑定",
        "森空岛解绑",
        "明日方舟签到",
        "签到详情",
        "全体签到",
        "全体签到详情",
        "树海肉鸽",
        "界园肉鸽",
        "萨卡兹肉鸽",
        "萨米肉鸽",
        "水月肉鸽",
        "傀影肉鸽",
        "森空岛角色",
        "切换方舟角色",
        "切换终末地角色",
        "角色更新",
        "全体角色更新",
        "资源更新",
        "战绩详情",
        "收藏战绩详情",
        "卫戍战绩",
        "方舟抽卡记录",
        "导入抽卡记录",
        "方舟干员",
        "终末地签到",
        "终末地全体签到",
        "终末地签到详情",
        "终末地全体签到详情",
        "ef",
        "zmd",
        "终末地抽卡记录",
        "战争回响",
    ]
    assert "森空岛绑定" not in _metadata_extra()["command_prefixes"]
    assert _metadata_extra()["command_prefix_boundaries"] == [
        "ef",
        "zmd",
        "切换终末地角色",
        "终末地签到",
        "终末地全体签到",
        "终末地签到详情",
        "终末地全体签到详情",
        "终末地抽卡记录",
        "战争回响",
        "卫戍战绩",
    ]


def test_garrison_help_uses_full_shortcut_only() -> None:
    item = next(item for item in _menu_data() if item["func"] == "卫戍战绩")

    assert item["trigger_condition"] == "**卫戍战绩** | `skland garrison`"
    assert " **快捷指令** ：`卫戍战绩`\n\n" in item["detail_des"]


def test_command_menu_groups_are_preserved() -> None:
    assert [item["group"] for item in _menu_data()] == [
        "账号与绑定",
        "账号与绑定",
        "账号与绑定",
        "明日方舟",
        "明日方舟",
        "明日方舟",
        "管理",
        "管理",
        "终末地",
        "终末地",
        "管理",
        "管理",
        "终末地",
        "终末地",
        "明日方舟",
        "明日方舟",
        "明日方舟",
        "明日方舟",
        "明日方舟",
        "终末地",
        "明日方舟",
        "账号与绑定",
        "管理",
        "管理",
        "其他",
        "管理",
    ]


def test_command_permissions_cover_help_menu() -> None:
    permissions = {row["id"]: row for row in _metadata_extra()["command_permissions"]}
    menu = _menu_data()
    command_ids = {item["command_permission"] for item in menu if "command_permission" in item}

    assert command_ids <= permissions.keys()
    assert all(item.get("command_permission") for item in menu if item["func"] != "暗语")
    assert "skland.efwar" in permissions
    assert {row["default"] for row in permissions.values()} == {"everyone"}
