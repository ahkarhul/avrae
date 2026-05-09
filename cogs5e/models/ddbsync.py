"""Stub — DDB character sync removed. DDBSheetSync is a no-op."""

from cogs5e.models.sheet.integrations import LiveIntegration


class DDBSheetSync(LiveIntegration):
    async def _do_sync_hp(self): pass
    async def _do_sync_coins(self): pass
    async def _do_sync_slots(self): pass
    async def _do_sync_consumable(self, consumable): pass
    async def _do_sync_death_saves(self): pass

    async def commit(self, ctx):
        pass
