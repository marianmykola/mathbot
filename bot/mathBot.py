import os
import random
from telegram import (
    Update, InlineKeyboardButton, InlineKeyboardMarkup,
    ReplyKeyboardMarkup, KeyboardButton
)
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    MessageHandler, filters, ContextTypes
)

TOKEN = os.getenv("BOT_TOKEN")

# ---- Cute messages for kids ----
CUTE_MESSAGES = [
    "Skvělé! Jsi jako matematická princezna! 👑",
    "Wow! To bylo rychlé! ⚡",
    "Úžasné! Tvůj mozek září! ✨🧠",
    "Jsi super chytrá! 🌟",
    "Paráda! Takhle počítají jen kouzelníci! 🪄"
]

REWARD_ITEMS = [
    "Virtuální jednorožec 🦄",
    "Kouzelné srdíčko 💖",
    "Zlatá hvězda ⭐",
    "Malý dráček 🐉",
    "Roztomilé koťátko 🐱"
]


# --- Generate tasks ---
def generate_task(operation):
    if operation == "mix":
        operation = random.choice(["add", "sub", "mul", "div"])

    # --- ADDITION: sum must be <= 100 ---
    if operation == "add":
        a = random.randint(1, 100)
        b = random.randint(1, 100 - a)
        return f"{a} + {b}", a + b

    # --- SUBTRACTION: positive only ---
    if operation == "sub":
        a = random.randint(1, 100)
        b = random.randint(1, a)
        return f"{a} - {b}", a - b

    # --- MULTIPLICATION ---
    if operation == "mul":
        a = random.randint(1, 10)
        b = random.randint(1, 10)
        return f"{a} × {b}", a * b

    # --- DIVISION (integer only) ---
    if operation == "div":
        b = random.randint(1, 10)
        c = random.randint(1, 10)
        a = b * c
        return f"{a} ÷ {b}", c


# --- Main menu keyboard ---
def reply_menu():
    return ReplyKeyboardMarkup(
        [
            [KeyboardButton("➕ Přidávání"), KeyboardButton("➖ Odečítání")],
            [KeyboardButton("✖️ Násobení"), KeyboardButton("➗ Dělení")],
            [KeyboardButton("🔀 Mix")],
            [KeyboardButton("⭐ Můj pokrok")],
            [KeyboardButton("🏠 Menu")]
        ],
        resize_keyboard=True
    )


# --- Start ---
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if "stars" not in context.user_data:
        context.user_data["stars"] = 0

    await update.message.reply_text("Vyber úlohu:", reply_markup=reply_menu())


# --- Handle menu buttons ---
async def menu_buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text

    mapping = {
        "➕ Přidávání": "add",
        "➖ Odečítání": "sub",
        "✖️ Násobení": "mul",
        "➗ Dělení": "div",
        "🔀 Mix": "mix"
    }

    if text == "🏠 Menu":
        await update.message.reply_text("Hlavní menu:", reply_markup=reply_menu())
        return

    # --- Progress ---
    if text == "⭐ Můj pokrok":
        stars = context.user_data.get("stars", 0)
        level = stars // 10 + 1
        prize = random.choice(REWARD_ITEMS)

        await update.message.reply_text(
            f"⭐ Tvé hvězdy: {stars}\n"
            f"🎀 Tvůj level: {level}\n"
            f"🎁 Dnešní dárek: {prize}",
            reply_markup=reply_menu()
        )
        return

    if text not in mapping:
        await update.message.reply_text("Neznámý příkaz.", reply_markup=reply_menu())
        return

    operation = mapping[text]
    task, result = generate_task(operation)

    context.user_data["correct_answer"] = result
    context.user_data["operation"] = operation

    # Generate answers
    answers = [result]
    while len(answers) < 4:
        wrong = random.randint(result - 10, result + 10)
        if wrong != result:
            answers.append(wrong)
    random.shuffle(answers)

    keyboard = [[InlineKeyboardButton(str(a), callback_data=f"ans_{a}")] for a in answers]

    await update.message.reply_text(
        f"Kolik je {task}?",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


# --- Check answers ---
async def answer_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    chosen = int(query.data.split("_")[1])
    correct = context.user_data.get("correct_answer")
    operation = context.user_data.get("operation")

    if chosen == correct:
        # add star
        context.user_data["stars"] = context.user_data.get("stars", 0) + 1
        text = random.choice(CUTE_MESSAGES)
    else:
        text = f"Špatně 😢 Správná odpověď je {correct}."

    keyboard = [[InlineKeyboardButton("Další příklad", callback_data="next")]]

    await query.edit_message_text(text=text, reply_markup=InlineKeyboardMarkup(keyboard))


# --- Next example ---
async def next_example(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    operation = context.user_data.get("operation")
    task, result = generate_task(operation)
    context.user_data["correct_answer"] = result

    answers = [result]
    while len(answers) < 4:
        wrong = random.randint(result - 10, result + 10)
        if wrong != result:
            answers.append(wrong)
    random.shuffle(answers)

    keyboard = [[InlineKeyboardButton(str(a), callback_data=f"ans_{a}")] for a in answers]

    await query.edit_message_text(
        f"Kolik je {task}?",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


# --- Main ---
def main():
    application = Application.builder().token(TOKEN).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT, menu_buttons))
    application.add_handler(CallbackQueryHandler(answer_handler, pattern=r"^ans_"))
    application.add_handler(CallbackQueryHandler(next_example, pattern=r"^next$"))

    application.run_polling()


if __name__ == "__main__":
    main()
