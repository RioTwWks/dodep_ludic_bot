from aiogram import Bot, Dispatcher
from aiogram.filters import Command, CommandObject
from aiogram.types import Message
import random
import asyncio

API_TOKEN = "   "

bot = Bot(token=API_TOKEN, parse_mode=None)
dp = Dispatcher()

users_balance = {}
total_bets_sum = 0

EMOJIS = ["7️⃣", "🍇", "🍒", "🍋"]
WEIGHTS = [1, 2, 3, 4]  # Вероятности выпадения символов

def combo_to_text(combo):
    return "".join(combo)

def generate_slot_combo():
    # 15% шанс на почти-джекпот: две 7️⃣ и один фрукт
    if random.random() < 0.15:
        fruit = random.choice(["🍇", "🍒", "🍋"])
        pattern = random.choice([
            ["7️⃣", "7️⃣", fruit],
            ["7️⃣", fruit, "7️⃣"],
            [fruit, "7️⃣", "7️⃣"]
        ])
        return pattern
    else:
        return random.choices(EMOJIS, weights=WEIGHTS, k=3)

@dp.message(Command("start"))
async def start_handler(message: Message):
    user_id = message.from_user.id
    users_balance[user_id] = 5000
    await message.answer(
        "Добро пожаловать в слот-бот 🎰!\n"
        "Ваш стартовый баланс: 5000 💰.\n"
        "Для игры используйте команду /bet <сумма>.\n"
        "Пример: /bet 250"
    )

@dp.message(Command("balance"))
async def balance_handler(message: Message):
    user_id = message.from_user.id
    balance = users_balance.get(user_id, 0)
    await message.answer(f"Ваш текущий баланс: {balance}")

@dp.message(Command("bet"))
async def slot_handler(message: Message, command: CommandObject):
    user_id = message.from_user.id

    if user_id not in users_balance:
        users_balance[user_id] = 5000  # стартовый баланс

    if not command.args:
        await message.answer("Укажите сумму ставки после команды /bet. Пример: /bet 250")
        return

    try:
        bet = int(command.args)
    except ValueError:
        await message.answer("Неверная сумма ставки. Введите число. Пример: /bet 250")
        return

    if bet <= 0:
        await message.answer("Ставка должна быть положительным числом.")
        return

    balance = users_balance[user_id]

    if bet > balance:
        await message.answer(f"Недостаточно средств. Ваш баланс: {balance}")
        return

    global total_bets_sum
    total_bets_sum += bet
    users_balance[user_id] -= bet

    combo = generate_slot_combo()
    combo_text = combo_to_text(combo)

    win = 0
    payout_text = ""

    if combo == ["7️⃣", "7️⃣", "7️⃣"]:
        win = total_bets_sum * 100
        payout_text = f"Выпало {combo_text}\n🎉 Джекпот! Вы выиграли 100x от всех ставок: {win}!"
        users_balance[user_id] += win
        total_bets_sum = 0
    elif combo == ["🍇", "🍇", "🍇"]:
        win = bet * 10
        payout_text = f"Выпало {combo_text}\n🎉 Вы выиграли 10x ставки: {win}!"
        users_balance[user_id] += win
    elif combo == ["🍒", "🍒", "🍒"]:
        win = bet * 5
        payout_text = f"Выпало {combo_text}\n🎉 Вы выиграли 5x ставки: {win}!"
        users_balance[user_id] += win
    elif combo == ["🍋", "🍋", "🍋"]:
        win = bet * 2
        payout_text = f"Выпало {combo_text}\n🎉 Вы выиграли 2x ставки: {win}!"
        users_balance[user_id] += win
    else:
        payout_text = f"Выпало {combo_text}\nВы проиграли ставку {bet}."

    balance = users_balance[user_id]
    await message.answer(f"{payout_text}\nВаш текущий баланс: {balance}")

if __name__ == "__main__":
    asyncio.run(dp.run_polling(bot))
