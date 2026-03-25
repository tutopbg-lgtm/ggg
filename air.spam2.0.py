from .. import loader, utils
from telethon.tl.types import Message
import asyncio
from datetime import datetime

@loader.tds
class SafeMaweiControlMod(loader.Module):
    """Авто-фарм и кейсы для бота Mawei с командным управлением"""
    strings = {"name": "SafeMaweiControl"}

    async def client_ready(self, client, db):
        self.client = client
        self.db = db
        self.mine_active = False
        self.cese_active = False
        self.mine_count = 0
        self.cese_count = 0

    @loader.command()
    async def mstats(self, message: Message):
        """Проверить текущее состояние и статистику"""
        mine_state = "✅ Работает" if self.mine_active else "❌ Спит"
        cese_state = "✅ Работает" if self.cese_active else "❌ Спит"
        await utils.answer(
            message,
            f"<b>[SafeMaweiControl]</b>\n"
            f"Шахта: {mine_state} — всего {self.mine_count} раз\n"
            f"Кейсы: {cese_state} — всего {self.cese_count} раз"
        )

    @loader.command()
    async def mine(self, message: Message):
        """.mine <кол-во> — копать указанное количество раз, .mine stop — остановить"""
        args = utils.get_args_raw(message)
        if args.lower() == "stop":
            self.mine_active = False
            await utils.answer(message, "🛑 Фарм шахты остановлен")
            return
        try:
            count = int(args)
        except Exception:
            await utils.answer(message, "❌ Укажи число после команды, например .mine 5")
            return

        self.mine_active = True
        await utils.answer(message, f"⛏ Начинаю копать {count} раз с задержкой 3 сек...")

        for _ in range(count):
            if not self.mine_active:
                break
            await self._click_button("Копать", message)
            await asyncio.sleep(3)

        self.mine_active = False
        await utils.answer(message, "✅ Фарм шахты завершён")

    @loader.command()
    async def cese(self, message: Message):
        """.cese <кол-во> — открыть указанное количество кейсов, .cese stop — остановить"""
        args = utils.get_args_raw(message)
        if args.lower() == "stop":
            self.cese_active = False
            await utils.answer(message, "🛑 Открытие кейсов остановлено")
            return
        try:
            count = int(args)
        except Exception:
            await utils.answer(message, "❌ Укажи число после команды, например .cese 3")
            return

        self.cese_active = True
        await utils.answer(message, f"🎁 Начинаю открывать {count} кейсов с задержкой 3 сек...")

        for _ in range(count):
            if not self.cese_active:
                break
            await self._click_button(["Открыть", "Кейс"], message)
            await asyncio.sleep(3)

        self.cese_active = False
        await utils.answer(message, "✅ Открытие кейсов завершено")

    async def _click_button(self, keywords, message: Message):
        """Внутренняя функция: ищет и кликает кнопку по ключевым словам"""
        if not getattr(message, "buttons", None):
            return
        if isinstance(keywords, str):
            keywords = [keywords]
        for row in message.buttons:
            for button in row:
                text = getattr(button, "text", "")
                if any(k in text for k in keywords):
                    now = datetime.now().strftime("%H:%M:%S")
                    try:
                        await message.click(button)
                        if "Копать" in text:
                            self.mine_count += 1
                            await utils.answer(message, f"⛏ [{now}] Копнул — всего {self.mine_count}")
                        else:
                            self.cese_count += 1
                            await utils.answer(message, f"🎁 [{now}] Открыл кейс — всего {self.cese_count}")
                        return
                    except Exception:
                        continue