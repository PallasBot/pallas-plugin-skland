import asyncio
from types import SimpleNamespace

import pytest
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine


@pytest.mark.asyncio
async def test_archive_upsert_survives_independent_writers_and_keeps_history_monotonic(tmp_path, monkeypatch):
    import nonebot_plugin_skland.services.garrison as service
    from nonebot_plugin_skland.model import Character, GarrisonMatch, SkUser

    engine = create_async_engine(f"sqlite+aiosqlite:///{tmp_path / 'garrison.db'}")
    sessions = async_sessionmaker(engine, expire_on_commit=False)
    async with engine.begin() as connection:
        for table in (SkUser.__table__, Character.__table__, GarrisonMatch.__table__):
            await connection.run_sync(table.create)
        await connection.exec_driver_sql(
            "INSERT INTO skland_user (id, owner_id, cred, cred_token) VALUES (1, 1, 'cred', 'token')"
        )
        await connection.exec_driver_sql(
            "INSERT INTO skland_characters "
            "(id, account_id, uid, role_id, app_code, channel_master_id, server_name, nickname, is_skland_default) "
            "VALUES (1, 1, 'uid', 'role', 'arknights', '1', '官服', '博士', 0)"
        )

    record = SimpleNamespace(
        id="same-record",
        activityId="same-activity",
        versionId="same-version",
        bandId="band",
        completeState=1,
        gameStartTs=100,
        gameEndTs=200,
        bondInfo=[],
        acBossInfo=[],
        joint_scene_id="same-scene",
    )

    def snapshot(*, in_history):
        archive_record = SimpleNamespace(**vars(record))
        if not in_history:
            archive_record.bandId = ""
        return SimpleNamespace(
            history=SimpleNamespace(
                records=[archive_record] if in_history else [],
                favourRecords=[archive_record] if not in_history else [],
            ),
            career=SimpleNamespace(bandBadges=[]),
        )

    original_upsert = service.upsert_garrison_matches
    both_ready = asyncio.Event()
    writer_count = 0

    async def synchronized_upsert(session, values):
        nonlocal writer_count
        writer_count += 1
        if writer_count == 2:
            both_ready.set()
        await both_ready.wait()
        await original_upsert(session, values)

    monkeypatch.setattr(service, "upsert_garrison_matches", synchronized_upsert)

    async def archive(data):
        async with sessions() as session:
            await service.archive_garrison_matches(session, 1, "same-activity", data)

    results = await asyncio.gather(
        archive(snapshot(in_history=True)),
        archive(snapshot(in_history=False)),
        return_exceptions=True,
    )
    assert results == [None, None]

    async with sessions() as session:
        row = await session.get(GarrisonMatch, (1, "same-activity", "same-record"))
        assert row is not None
        assert row.in_history is True
        assert row.band_id == "band"

    async with sessions() as session:
        await service.archive_garrison_matches(session, 1, "same-activity", snapshot(in_history=False))
    async with sessions() as session:
        row = await session.get(GarrisonMatch, (1, "same-activity", "same-record"))
        assert row is not None
        assert row.in_history is True

    await engine.dispose()
