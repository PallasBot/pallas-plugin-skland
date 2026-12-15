"""
nonebot-plugin-skland

通过森空岛查询游戏数据
"""

from nonebot import get_plugin_by_module_name, require
from nonebot.adapters import Bot
from nonebot.plugin import PluginMetadata, inherit_supported_adapters

require("nonebot_plugin_orm")
require("nonebot_plugin_user")
require("nonebot_plugin_argot")
require("nonebot_plugin_alconna")
require("nonebot_plugin_localstore")
require("nonebot_plugin_htmlrender")
require("nonebot_plugin_apscheduler")
require("nonebot_plugin_waiter")

_waiter_plugin = get_plugin_by_module_name("nonebot_plugin_waiter")
if _waiter_plugin is not None:
    _waiter_meta = getattr(_waiter_plugin, "metadata", None)
    _waiter_extra = getattr(_waiter_meta, "extra", None)
    if isinstance(_waiter_extra, dict):
        _waiter_route = _waiter_extra.setdefault("ingress_route", {})
        if isinstance(_waiter_route, dict):
            _waiter_route["passive"] = True

from nonebot_plugin_user import UserSession
from nonebot_plugin_orm import async_scoped_session
from nonebot_plugin_alconna import At, Match, MsgId, Arparma, MsgTarget
from nonebot_plugin_alconna.builtins.extensions import ReplyRecordExtension

from . import hook as hook
from .config import Config
from .matcher import skland
from .extras import extra_data
from . import tasks as tasks  # noqa: F401

__plugin_meta__ = PluginMetadata(
    name="森空岛",
    description="通过森空岛查询游戏数据",
    usage="skland --help",
    config=Config,
    type="application",
    homepage="https://github.com/PallasBot/pallas-plugin-skland",
    supported_adapters=inherit_supported_adapters("nonebot_plugin_alconna"),
    extra={
        "author": "FrostN0v0 <1614591760@qq.com>",
        "version": "0.7.15",
        "help_tag": "tool",
        "command_prefixes": [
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
        ],
        "command_prefix_boundaries": [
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
        ],
        "command_permissions": [
            {"id": "skland.bind", "label": "绑定森空岛账号", "default": "everyone"},
            {"id": "skland.qrcode", "label": "扫码绑定森空岛账号", "default": "everyone"},
            {"id": "skland.unbind", "label": "解绑森空岛账号", "default": "everyone"},
            {"id": "skland.card", "label": "明日方舟角色卡片", "default": "everyone"},
            {"id": "skland.arksign.sign", "label": "明日方舟签到", "default": "everyone"},
            {"id": "skland.arksign.status", "label": "明日方舟签到详情", "default": "everyone"},
            {"id": "skland.sign_all", "label": "全体签到", "default": "everyone"},
            {"id": "skland.sign_all_status", "label": "全体签到详情", "default": "everyone"},
            {"id": "skland.efsign.sign", "label": "终末地签到", "default": "everyone"},
            {"id": "skland.efsign.status", "label": "终末地签到详情", "default": "everyone"},
            {"id": "skland.efsign_all", "label": "终末地全体签到", "default": "everyone"},
            {"id": "skland.efsign_all_status", "label": "终末地全体签到详情", "default": "everyone"},
            {"id": "skland.efcard", "label": "终末地角色卡片", "default": "everyone"},
            {"id": "skland.rogue", "label": "肉鸽战绩查询", "default": "everyone"},
            {"id": "skland.rginfo", "label": "肉鸽战绩详情", "default": "everyone"},
            {"id": "skland.garrison", "label": "卫戍协议战绩查询", "default": "everyone"},
            {"id": "skland.gacha", "label": "明日方舟抽卡记录", "default": "everyone"},
            {"id": "skland.import", "label": "导入抽卡记录", "default": "everyone"},
            {"id": "skland.box", "label": "方舟干员查询", "default": "everyone"},
            {"id": "skland.efgacha", "label": "终末地抽卡记录", "default": "everyone"},
            {"id": "skland.efwar", "label": "战争回响", "default": "everyone"},
            {"id": "skland.char", "label": "账号角色管理", "default": "everyone"},
            {"id": "skland.char_update_all", "label": "全体角色更新", "default": "everyone"},
            {"id": "skland.sync", "label": "资源更新", "default": "everyone"},
            {"id": "skland.shortcut", "label": "自定义指令", "default": "everyone"},
        ],
        "menu_data": extra_data["menu_data"],
        "pmn": extra_data["pmn"],
    },
)


@skland.assign("role", or_not=True)
async def _(session: async_scoped_session, user_session: UserSession, target: Match[At | int], result: Arparma):
    """角色卡片查询"""
    from .commands.card import card_handler

    if result.subcommands:
        await skland.finish("请将 -r/--role 放在需要选角的具体子命令后使用")
    await card_handler(session, user_session, target, role_index=result.query("role.role_index"))


@skland.assign("bind")
async def _(
    token: Match[str],
    result: Arparma,
    user_session: UserSession,
    msg_target: MsgTarget,
    session: async_scoped_session,
):
    """绑定森空岛账号"""
    from .commands.bind import bind_handler

    await bind_handler(token, result, user_session, msg_target, session)


@skland.assign("qrcode")
async def _(user_session: UserSession, session: async_scoped_session):
    """二维码绑定森空岛账号"""
    from .commands.bind import qrcode_handler

    await qrcode_handler(user_session, session)


@skland.assign("unbind")
async def _(
    user_session: UserSession,
    session: async_scoped_session,
):
    """解绑森空岛账号"""
    from .commands.bind import unbind_handler

    await unbind_handler(user_session, session)


@skland.assign("arksign.sign")
async def _(
    user_session: UserSession,
    session: async_scoped_session,
    result: Arparma,
):
    """明日方舟森空岛签到"""
    from .commands.arksign import arksign_sign_handler

    await arksign_sign_handler(user_session, session, result.query("arksign.sign.role.role_index"), result)


@skland.assign("arksign.status")
async def arksign_status(
    user_session: UserSession,
    session: async_scoped_session,
    bot: Bot,
    result: Arparma,
):
    """查看签到状态"""
    from .commands.arksign import arksign_status_handler

    await arksign_status_handler(
        user_session, session, bot, result, role_index=result.query("arksign.status.role.role_index")
    )


@skland.assign("arksign.all")
async def _(
    user_session: UserSession,
    session: async_scoped_session,
    bot: Bot,
):
    """签到所有绑定角色"""
    from .commands.arksign import arksign_all_handler

    await arksign_all_handler(user_session, session, bot)


@skland.assign("char")
async def _(
    user_session: UserSession,
    session: async_scoped_session,
    result: Arparma,
):
    """Manage Skland accounts and default roles."""
    from .commands.char import char_handler

    await char_handler(user_session, session, result)


@skland.assign("sync")
async def _(
    user_session: UserSession,
    result: Arparma,
):
    """同步游戏资源"""
    from .commands.sync import sync_handler

    await sync_handler(user_session, result)


@skland.assign("rogue")
async def _(
    user_session: UserSession,
    session: async_scoped_session,
    result: Arparma,
    target: Match[At | int],
):
    """获取明日方舟肉鸽战绩"""
    from .commands.rogue import rogue_handler

    await rogue_handler(user_session, session, result, target, role_index=result.query("rogue.role.role_index"))


@skland.assign("rginfo")
async def _(
    id: Match[int],
    msg_id: MsgId,
    ext: ReplyRecordExtension,
    result: Arparma,
    user_session: UserSession,
    session: async_scoped_session,
):
    """获取明日方舟肉鸽战绩详情"""
    from .commands.rogue import rginfo_handler

    await rginfo_handler(
        id, msg_id, ext, result, user_session, session, role_index=result.query("rginfo.role.role_index")
    )


@skland.assign("garrison")
async def _(
    user_session: UserSession,
    session: async_scoped_session,
    target: Match[At | int],
    bot: Bot,
    result: Arparma,
):
    """查询卫戍协议战绩"""
    from .commands.garrison import garrison_handler

    await garrison_handler(
        user_session,
        session,
        target,
        bot,
        role_index=result.query("garrison.role.role_index"),
        record_index=result.query("garrison.index.record_index"),
        favored=result.find("garrison.favored"),
        show_all=result.find("garrison.all"),
    )


@skland.assign("gacha")
async def _(
    user_session: UserSession,
    session: async_scoped_session,
    begin: Match[int],
    limit: Match[int],
    target: Match[At | int],
    bot: Bot,
    result: Arparma,
):
    """查询明日方舟抽卡记录"""
    from .commands.gacha import gacha_handler

    await gacha_handler(
        user_session, session, begin, limit, target, bot, role_index=result.query("gacha.role.role_index")
    )


@skland.assign("import")
async def _(url: Match[str], user_session: UserSession, session: async_scoped_session, result: Arparma):
    """导入明日方舟抽卡记录"""
    from .commands.gacha import import_handler

    await import_handler(url, user_session, session, role_index=result.query("import.role.role_index"))


@skland.assign("efsign.sign")
async def _(
    user_session: UserSession,
    session: async_scoped_session,
    result: Arparma,
):
    """终末地森空岛签到"""
    from .commands.endfield import ef_sign_handler

    await ef_sign_handler(user_session, session, result.query("efsign.sign.role.role_index"), result)


@skland.assign("efsign.status")
async def efsign_status(
    user_session: UserSession,
    session: async_scoped_session,
    bot: Bot,
    result: Arparma,
):
    """查看终末地签到状态"""
    from .commands.endfield import ef_sign_status_handler

    await ef_sign_status_handler(
        user_session, session, bot, result, role_index=result.query("efsign.status.role.role_index")
    )


@skland.assign("efsign.all")
async def _(
    user_session: UserSession,
    session: async_scoped_session,
    bot: Bot,
):
    """签到所有终末地绑定角色"""
    from .commands.endfield import ef_sign_all_handler

    await ef_sign_all_handler(user_session, session, bot)


@skland.assign("efcard")
async def _(
    user_session: UserSession,
    session: async_scoped_session,
    target: Match[At | int],
    result: Arparma,
):
    """查询终末地绑定角色"""
    from .commands.endfield import efcard_handler

    show_all = result.find("efcard.all")
    is_simple = result.find("efcard.simple")
    await efcard_handler(
        user_session, session, target, show_all, is_simple, role_index=result.query("efcard.role.role_index")
    )


@skland.assign("efwar")
async def _(
    user_session: UserSession,
    session: async_scoped_session,
    target: Match[At | int],
    season_id: Match[int],
    week_id: Match[int],
    result: Arparma,
):
    """查询终末地战争回响战绩"""
    from .commands.endfield import ef_war_echoes_handler

    await ef_war_echoes_handler(
        user_session,
        session,
        target,
        role_index=result.query("efwar.role.role_index"),
        season_id=season_id.result if season_id.available else None,
        week_id=week_id.result if week_id.available else None,
    )


@skland.assign("efgacha")
async def _(
    user_session: UserSession,
    session: async_scoped_session,
    begin: Match[int],
    limit: Match[int],
    target: Match[At | int],
    bot: Bot,
    result: Arparma,
):
    """查询终末地抽卡记录"""
    from .commands.endfield import ef_gacha_history_handler

    await ef_gacha_history_handler(
        user_session, session, begin, limit, target, bot, role_index=result.query("efgacha.role.role_index")
    )


@skland.assign("box")
async def _(
    session: async_scoped_session,
    user_session: UserSession,
    target: Match[At | int],
    filters: Match[tuple[str, ...]],
    ownership: Match[str],
    rarities: Match[str],
    professions: Match[str],
    branches: Match[str],
    positions: Match[str],
    genders: Match[str],
    factions: Match[str],
    races: Match[str],
    potentials: Match[str],
    name: Match[str],
    sort: Match[str],
    bot: Bot,
    result: Arparma,
):
    """明日方舟干员查询"""
    from .commands.box import box_handler

    await box_handler(
        session,
        user_session,
        target,
        filters,
        ownership,
        rarities,
        professions,
        branches,
        positions,
        genders,
        factions,
        races,
        potentials,
        name,
        sort,
        bot,
        role_index=result.query("box.role.role_index"),
    )
