from aiogram import Bot, Dispatcher
from aiogram.filters import Command, CommandObject
from aiogram.types import Message
from aiogram.client.session.aiohttp import AiohttpSession
import aiohttp
import random
import asyncio
import time

API_TOKEN = "8130812630:AAGy8tagyoTykyeDlrIVdrMPlKCzasjdbwI"  # <-- ВСТАВЬТЕ СЮДА СВОЙ ТОКЕН

session = AiohttpSession(proxy='http://192.168.250.193:3128/')
bot = Bot(token=API_TOKEN, session=session, parse_mode=None)
dp = Dispatcher()

users_balance = {}
last_dodep_time = {}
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

    # Если пользователь впервые, даём стартовый баланс
    if user_id not in users_balance:
        users_balance[user_id] = 5000
        text = (
            "Добро пожаловать в слот-бот 🎰!\n"
            "Вам начислено 5000 💰 стартового баланса.\n"
        )
    else:
        text = "Вы уже зарегистрированы в слот-боте 🎰.\n"

    balance = users_balance[user_id]
    text += (
        f"Ваш текущий баланс: {balance} 💰\n"
        "Для игры используйте команду /bet <сумма>.\n"
        "Пример: /bet 250\n\n"
        "Команду /dodep можно использовать раз в сутки для пополнения баланса."
    )

    await message.answer(text)

@dp.message(Command("balance"))
async def balance_handler(message: Message):
    user_id = message.from_user.id
    balance = users_balance.get(user_id, 0)
    await message.answer(f"Ваш текущий баланс: {balance}")

@dp.message(Command("dodep"))
async def dodep_handler(message: Message, command: CommandObject):
    user_id = message.from_user.id
    now = time.time()
    last_time = last_dodep_time.get(user_id, 0)

    if now - last_time < 86400:
        await message.answer("⌛️ Пополнение доступно раз в сутки. Попробуйте позже.")
        return

    amount = 5000
    users_balance[user_id] = users_balance.get(user_id, 0) + amount
    last_dodep_time[user_id] = now
    await message.answer(f"💸 Баланс пополнен на {amount}.\nВаш новый баланс: {users_balance[user_id]}")

@dp.message(Command("bet"))
async def slot_handler(message: Message, command: CommandObject):
    user_id = message.from_user.id

    if user_id not in users_balance:
        users_balance[user_id] = 5000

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
        payout_text = f"🎰 Крутим барабаны...\n————————\n| {combo_text[0]} | {combo_text[1]} | {combo_text[2]} |\n————————\n🎉 Джекпот! Вы выиграли 100x от всех ставок: {win}!"
        users_balance[user_id] += win
        total_bets_sum = 0
    elif combo == ["🍇", "🍇", "🍇"]:
        win = bet * 10
        payout_text = f"🎰 Крутим барабаны...\n————————\n| {combo_text[0]} | {combo_text[1]} | {combo_text[2]} |\n————————\n🎉 Вы выиграли 10x ставки: {win}!"
        users_balance[user_id] += win
    elif combo == ["🍒", "🍒", "🍒"]:
        win = bet * 5
        payout_text = f"🎰 Крутим барабаны...\n————————\n| {combo_text[0]} | {combo_text[1]} | {combo_text[2]} |\n————————\n🎉 Вы выиграли 5x ставки: {win}!"
        users_balance[user_id] += win
    elif combo == ["🍋", "🍋", "🍋"]:
        win = bet * 2
        payout_text = f"🎰 Крутим барабаны...\n————————\n| {combo_text[0]} | {combo_text[1]} | {combo_text[2]} |\n————————\n🎉 Вы выиграли 2x ставки: {win}!"
        users_balance[user_id] += win
    else:
        payout_text = f"🎰 Крутим барабаны...\n————————\n| {combo_text[0]} | {combo_text[1]} | {combo_text[2]} |\n————————\nВы проиграли ставку {bet}.\n😢 Повезёт в следующий раз!"

    balance = users_balance[user_id]
    await message.answer(f"{payout_text}\nВаш текущий баланс: {balance}")

if __name__ == "__main__":
    asyncio.run(dp.run_polling(bot))
