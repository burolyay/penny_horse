import asyncio
import aiosqlite
import csv
import os
import io
import aiohttp
import re
from decimal import Decimal, InvalidOperation
from aiogram.filters import Command
from aiogram import types
from aiogram.types import BufferedInputFile
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from decimal import Decimal, InvalidOperation

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_NAME = os.path.join(BASE_DIR, "finance.db")

BOT_TOKEN = os.getenv("BOT_TOKEN")
DB_NAME = "finance.db"
EXCHANGE_API_KEY = "df82730eee429125fd9af1b148d6b38b"
CURRENCY_RE = re.compile(r"^[A-Z]{3}$")
bot = Bot(BOT_TOKEN)
dp = Dispatcher()

# ---------------- TEXTS ----------------

TEXT = {

    # ---------- LANGUAGE ----------
    "choose_lang": {
        "en": "Choose your language 😜:",
        "ru": "Выберите язык 😜:",
        "uz": "Tilni tanlang 😜:"
    },

    "welcome": {
        "en": "Welcome to Penny Horse 💸\nYour personal finance assistant.",
        "ru": "Добро пожаловать в Penny Horse 💸\nВаш личный финансовый помощник.",
        "uz": "Penny Horse 💸 ga xush kelibsiz\nShaxsiy moliya yordamchingiz."
    },

    # ---------- HELP ----------
    "help": {
        "en": (
            "Commands 💾 ( / is optional ):\n\n"
            "➕ /income <amount> [category]\n"
            "➖ /expense <amount> [category]\n"
            "👛 /balance\n"
            "🧾 /summary\n"
            "📟 /export\n"
            "🥳 /goal <name> <target>\n"
            "🗑 /delete <goal id>\n"
        ),
        "ru": (
            "Команды 💾 ( / необязателен ):\n\n"
            "➕ /income (доход) <сумма> [категория]\n"
            "➖ /expence (расход) <сумма> [категория]\n"
            "👛 /balance (баланс) \n"
            "🧾 /summary (отчет/отчёт)\n"
            "📟 /export (экспорт)\n"
            "🥳 /goal (цель) <название> <цель>\n"
            "🗑 /delete <id цели>\n"
        ),
        "uz": (
            "Buyruqlar 💾 ( / shart emas ):\n\n"
            "➕ /income (daromad) <miqdor> [kategoriya]\n"
            "➖ /expense (xarajat) <miqdor> [kategoriya]\n"
            "👛 /balance (hisob) \n"
            "🧾 /summary (hisobot) \n"
            "📟 /export (yuklash) \n"
            "🥳 /goal (maqsad) <nomi> <maqsad>\n"
            "🗑 /delete <maqsad id>\n"
        )
    },

    # ---------- ERRORS ----------
    "invalid_amount": {
        "en": "Invalid amount.",
        "ru": "Неверная сумма.",
        "uz": "Noto'g'ri miqdor."
    },

    "not_enough": {
        "en": "Not enough balance.",
        "ru": "Недостаточно средств.",
        "uz": "Yetarli mablag' yo'q."
    },


    # ---------- TRANSACTIONS ----------
    "income_added": {
        "en": "Income added: ➕ {amount}",
        "ru": "Доход добавлен: ➕ {amount}",
        "uz": "Daromad qo'shildi:➕ {amount}"
    },

    "expense_added": {
        "en": "Expense recorded: ➖ {amount}",
        "ru": "Расход записан: ➖ {amount}",
        "uz": "Xarajat yozildi: ➖ {amount}"
    },

    "category_used": {
        "en": "Category: {category}",
        "ru": "Категория: {category}",
        "uz": "Kategoriya: {category}"
    },

    # ---------- HISTORY ----------
    "history_title": {
        "en": "Transaction history 📘:",
        "ru": "История операций 📘:",
        "uz": "Operatsiyalar tarixi 📘:"
    },

    "history_filtered": {
        "en": "Filtered history 📖:",
        "ru": "Отфильтрованная история 📖:",
        "uz": "Filtrlangan tarix 📖:"
    },

    "history_empty": {
        "en": "No transactions yet 📚.",
        "ru": "Пока нет операций 📚.",
        "uz": "Hozircha operatsiyalar yo‘q 📚."
    },

    "history_none_filtered": {
        "en": "No records for selected filters 📕.",
        "ru": "Нет записей по выбранным фильтрам 📕.",
        "uz": "Tanlangan filtrlar bo‘yicha yozuvlar yo‘q 📕."
    },

    "history_row": {
        "en": "{sign}{amount} · {category} · {date}",
        "ru": "{sign}{amount} · {category} · {date}",
        "uz": "{sign}{amount} · {category} · {date}"
    },

    # ---------- SUMMARY ----------
    "summary_title": {
        "en": "Monthly summary 🧾:",
        "ru": "Итог за месяц 🧾:",
        "uz": "Oylik xulosa 🧾:"
    },

    "summary_income": {
        "en": "Income ➕:",
        "ru": "Доход ➕:",
        "uz": "Daromad ➕:"
    },

    "summary_expense": {
        "en": "Expenses ➖:",
        "ru": "Расходы ➖:",
        "uz": "Xarajatlar ➖:"
    },

    # ---------- CSV ----------
    "csv_ready": {
        "en": "Your CSV file is ready.",
        "ru": "Ваш CSV файл готов. ",
        "uz": "CSV faylingiz tayyor."
    },

    # ---------- GOALS ----------
    "goal_usage": {
        "en": "Usage: goal <name> <amount>\nExample: goal New Phone 500",
        "ru": "Использование: цель <название> <сумма>\nПример: цель Телефон 500",
        "uz": "Foydalanish: maqsad <nom> <summa>\nMisol: maqsad Telefon 500"
    },
    "goal_created": {
        "en": "🎯 Goal created: {name} — {amount}",
        "ru": "🎯 Цель создана: {name} — {amount}",
        "uz": "🎯 Maqsad yaratildi: {name} — {amount}"
    },
    "no_goals": {
        "en": "You have no goals yet. 😢",
        "ru": "У вас пока нет целей. 😢",
        "uz": "Hozircha maqsadlaringiz yo'q. 😢"
    },

    "goal_deleted": {
        "en": "Goal '{name}' deleted 🗑.",
        "ru": "Цель '{name}' удалена 🗑.",
        "uz": "'{name}' maqsadi o'chirildi 🗑."
    },

    "goal_not_found": {
        "en": "Goal not found 🧐.",
        "ru": "Цель не найдена 🧐.",
        "uz": "Maqsad topilmadi 🧐."
    },

    # --- CURRENCY ---
    "convert_usage": {
        "en": "Usage: /convert <amount> <FROM> <TO>\nExample: /convert 100 USD EUR",
        "ru": "Использование: /convert <сумма> <ИЗ> <В>\nПример: /convert 100 USD EUR",
        "uz": "Foydalanish: /convert <miqdor> <DAN> <GA>\nMisol: /convert 100 USD EUR"
    },
    "convert_failed": {
        "en": "Failed to fetch exchange rate. Try again later.",
        "ru": "Не удалось получить курс валют. Попробуйте позже.",
        "uz": "Valyuta kursini olishda xatolik. Keyinroq urinib ko‘ring."
    },
    "invalid_amount": {
        "en": "Invalid amount.",
        "ru": "Неверная сумма.",
        "uz": "Noto‘g‘ri miqdor."
    },

    "convert_result": {
        "en": "{amount} {from_cur} = {result} {to_cur}\nRate: 1 {from_cur} = {rate} {to_cur}",
        "ru": "{amount} {from_cur} = {result} {to_cur}\nКурс: 1 {from_cur} = {rate} {to_cur}",
        "uz": "{amount} {from_cur} = {result} {to_cur}\nKurs: 1 {from_cur} = {rate} {to_cur}"
    },

    "choose_currency": {
        "en": "Please choose your currency:",
        "ru": "Пожалуйста, выберите валюту:",
        "uz": "Valyutani tanlang:"
    },
    "currency_set": {
        "en": "Currency successfully set to 💸 {currency}.",
        "ru": "Валюта успешно установлена 💸: {currency}.",
        "uz": "Valyuta o‘rnatildi 💸: {currency}."
    },

    # --- BALANCE ---
    "balance": {
        "en": "Your balance 👛: {amount}",
        "ru": "Ваш баланс 👛: {amount}",
        "uz": "Balansingiz 👛: {amount}"
    },

    "goal_completed": {
        "en": "Goal achieved: {name} 🎉",
        "ru": "Цель достигнута: {name} 🎉",
        "uz": "Maqsadga erishildi: {name} 🎉"
    },
}

CSV_HEADERS = {
    "en": ["Date", "Type", "Category", "Amount", "Note"],
    "ru": ["Дата", "Тип", "Категория", "Сумма", "Заметка"],
    "uz": ["Sana", "Turi", "Kategoriya", "Miqdor", "Izoh"]
}

# ---------------- DATABASE ----------------
async def init_db():
    schema = """
CREATE TABLE IF NOT EXISTS users (
    user_id     INTEGER PRIMARY KEY,
    language    TEXT NOT NULL DEFAULT 'en',
    currency    TEXT NOT NULL DEFAULT 'USD',
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS wallets (
    wallet_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id     INTEGER NOT NULL UNIQUE,
    balance     REAL NOT NULL DEFAULT 0 CHECK (balance >= 0),
    updated_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS categories (
    category_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT NOT NULL,
    type        TEXT NOT NULL CHECK (type IN ('income','expense')),
    UNIQUE(name, type)
);

CREATE TABLE IF NOT EXISTS goals (
    goal_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    target_amount REAL NOT NULL,
    saved_amount REAL NOT NULL DEFAULT 0,
    completed INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS transactions (
    transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id        INTEGER NOT NULL,
    wallet_id      INTEGER NOT NULL,
    category_id    INTEGER NOT NULL,
    amount         REAL NOT NULL CHECK (amount > 0),
    type           TEXT NOT NULL CHECK (type IN ('income','expense')),
    note           TEXT,
    created_at     TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (wallet_id) REFERENCES wallets(wallet_id),
    FOREIGN KEY (category_id) REFERENCES categories(category_id)
);
"""

    async with aiosqlite.connect(DB_NAME) as db:
        await db.executescript(schema)
        await db.commit()

# ---------------- HELPERS ----------------
        
CURRENCY_SYMBOLS = {
    "USD": "$",
    "EUR": "€",
    "RUB": "₽",
    "UZS": "so'm"
}

def is_currency(token: str) -> bool:
    return bool(CURRENCY_RE.match(token.upper()))
def format_money(amount: float, currency: str) -> str:
    symbol = CURRENCY_SYMBOLS.get(currency, currency)
    return f"{amount:.2f} {symbol}"

async def get_currency(user_id: int) -> str:
    async with aiosqlite.connect(DB_NAME) as db:
        cur = await db.execute(
            "SELECT currency FROM users WHERE user_id=?",
            (user_id,)
        )
        row = await cur.fetchone()
        return row[0] if row else "USD"

def detect_lang_from_tg(tg_lang: str | None) -> str:
    if not tg_lang:
        return "en"
    tg_lang = tg_lang.lower()
    if tg_lang.startswith("ru"):
        return "ru"
    if tg_lang.startswith("uz"):
        return "uz"
    return "en"


def parse_amount(value: str) -> Decimal | None:
    try:
        a = Decimal(value)
        return a if a > 0 else None
    except InvalidOperation:
        return None

async def get_lang(user_id: int) -> str:
    async with aiosqlite.connect(DB_NAME) as db:
        cur = await db.execute("SELECT language FROM users WHERE user_id=?", (user_id,))
        row = await cur.fetchone()
        return row[0] if row else "en"

async def get_balance(user_id: int) -> Decimal:
    async with aiosqlite.connect(DB_NAME) as db:
        cur = await db.execute("SELECT balance FROM wallets WHERE user_id=?", (user_id,))
        row = await cur.fetchone()
        return Decimal(row[0]) if row else Decimal(0)
    
async def get_category_id(db, name: str, tx_type: str) -> int:
    # 1. Try to get existing category
    cur = await db.execute(
        "SELECT category_id FROM categories WHERE name=? AND type=?",
        (name, tx_type)
    )
    row = await cur.fetchone()

    if row:
        return row[0]

    # 2. Create category if not exists
    cur = await db.execute(
        "INSERT INTO categories (name, type) VALUES (?, ?)",
        (name, tx_type)
    )
    return cur.lastrowid

async def get_or_create_category(db, name, tx_type):
    cur = await db.execute(
        "SELECT category_id FROM categories WHERE name = ? AND type = ?",
        (name.lower(), tx_type)
    )
    row = await cur.fetchone()

    if row:
        return row[0]

    cur = await db.execute(
        "INSERT INTO categories (name, type) VALUES (?, ?)",
        (name.lower(), tx_type)
    )
    return cur.lastrowid

async def fetch_exchange_rate(from_cur: str, to_cur: str) -> Decimal | None:
    url = "https://api.exchangerate.host/convert"
    params = {
        "from": from_cur,
        "to": to_cur,
        "amount": 1
    }

    async with aiohttp.ClientSession() as session:
        async with session.get(url, params=params, timeout=10) as resp:
            if resp.status != 200:
                return None

            data = await resp.json()
            rate = data.get("result")

            if rate is None:
                return None

            return Decimal(str(rate))

async def get_exchange_rate(frm: str, to: str) -> Decimal | None:
    url = f"https://open.er-api.com/v6/latest/{frm.upper()}"

    async with aiohttp.ClientSession() as session:
        async with session.get(url, timeout=10) as resp:
            if resp.status != 200:
                return None

            data = await resp.json()
            rates = data.get("rates", {})
            rate = rates.get(to.upper())

            if rate is None:
                return None

            return Decimal(str(rate))




async def export_csv(msg: types.Message):
    user_id = msg.from_user.id
    lang = await get_lang(user_id)
    currency = await get_currency(user_id)

    CSV_HEADERS = {
        "en": ["Date", "Type", "Category", "Amount", "Note"],
        "ru": ["Дата", "Тип", "Категория", "Сумма", "Заметка"],
        "uz": ["Sana", "Turi", "Kategoriya", "Miqdor", "Izoh"]
    }

    async with aiosqlite.connect(DB_NAME) as db:
        cur = await db.execute(
            """
            SELECT t.created_at, t.type, c.name, t.amount, t.note
            FROM transactions t
            JOIN categories c ON c.category_id = t.category_id
            WHERE t.user_id = ?
            ORDER BY t.created_at DESC
            """,
            (user_id,)
        )
        rows = await cur.fetchall()

    if not rows:
        await msg.answer(TEXT["history_empty"][lang])
        return

    # ✅ CORRECT BUFFER
    buffer = io.StringIO()
    writer = csv.writer(
        buffer,
        delimiter=";",              # IMPORTANT for Excel
        quoting=csv.QUOTE_MINIMAL
    )

    # Header
    writer.writerow(CSV_HEADERS.get(lang, CSV_HEADERS["en"]))

    # Rows
    for created_at, ttype, category, amount, note in rows:
        writer.writerow([
            created_at[:10],
            ttype,
            category,
            f"{amount:.2f}",          # keep pure number for Excel
            note or ""
        ])

    # ✅ UTF-8 WITH BOM (CRITICAL)
    csv_bytes = buffer.getvalue().encode("utf-8-sig")
    buffer.close()

    await msg.answer_document(
        BufferedInputFile(
            csv_bytes,
            filename="penny_piggy_history.csv"
        )
    )

def parse_history_filters(args: list[str]):
    ttype = None
    category = None
    days = None

    for a in args:
        if a in ("income", "expense"):
            ttype = a
        elif a == "week":
            days = 7
        elif a == "month":
            days = 30
        else:
            category = a

    return ttype, category, days

async def monthly_summary(msg: types.Message):
    lang = await get_lang(msg.from_user.id)
    currency = await get_currency(msg.from_user.id)

    async with aiosqlite.connect(DB_NAME) as db:
        cur = await db.execute("""
            SELECT type, SUM(amount)
            FROM transactions
            WHERE user_id=?
            AND strftime('%Y-%m', created_at)=strftime('%Y-%m','now')
            GROUP BY type
        """, (msg.from_user.id,))
        rows = await cur.fetchall()

    income = Decimal(0)
    expense = Decimal(0)

    for t, s in rows:
        if t == "income":
            income = Decimal(s or 0)
        else:
            expense = Decimal(s or 0)

    month = asyncio.get_running_loop().time()
    text = TEXT["summary_title"][lang].format(month="current") + "\n\n"
    text += f"{TEXT['summary_income'][lang]} {format_money(income, currency)}\n"
    text += f"{TEXT['summary_expense'][lang]} {format_money(expense, currency)}"

    await msg.answer(text)



# ---------------- START & LANGUAGE ----------------
def currency_kb(lang: str):
    labels = {
        "en": [("USD $", "USD"), ("EUR €", "EUR"), ("RUB ₽", "RUB"), ("UZS so'm", "UZS")],
        "ru": [("USD $", "USD"), ("EUR €", "EUR"), ("RUB ₽", "RUB"), ("UZS so'm", "UZS")],
        "uz": [("USD $", "USD"), ("EUR €", "EUR"), ("RUB ₽", "RUB"), ("UZS so'm", "UZS")]
    }[lang]

    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=name, callback_data=f"setcur_{code}")]
        for name, code in labels
    ])

@dp.message(Command("start"))
async def start(msg: types.Message):
    lang = detect_lang_from_tg(msg.from_user.language_code)

    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "INSERT OR IGNORE INTO users(user_id, language) VALUES (?, ?)",
            (msg.from_user.id, lang)
        )
        await db.execute(
            "INSERT OR IGNORE INTO wallets(user_id) VALUES (?)",
            (msg.from_user.id,)
        )
        await db.commit()

    kb = InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="English 🇬🇧", callback_data="lang_en"),
        InlineKeyboardButton(text="Русский 🇷🇺", callback_data="lang_ru"),
        InlineKeyboardButton(text="O‘zbek 🇺🇿", callback_data="lang_uz")
    ]])

    await msg.answer(TEXT["choose_lang"]["en"], reply_markup=kb)


@dp.callback_query(lambda c: c.data.startswith("lang_"))
async def set_language(cb: types.CallbackQuery):
    lang = cb.data.split("_")[1]

    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "UPDATE users SET language=? WHERE user_id=?",
            (lang, cb.from_user.id)
        )
        await db.commit()

    await cb.message.edit_text(
        TEXT["choose_currency"][lang],
        reply_markup=currency_kb(lang)
    )
    await cb.answer()

@dp.callback_query(lambda c: c.data.startswith("setcur_"))
async def setcurrency_cb(cb: types.CallbackQuery):
    currency = cb.data.replace("setcur_", "")
    user_id = cb.from_user.id
    lang = await get_lang(user_id)

    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "UPDATE users SET currency=? WHERE user_id=?",
            (currency, user_id)
        )
        await db.commit()

    await cb.message.edit_text(
        TEXT["welcome"][lang] + "\n\n" + TEXT["help"][lang]
    )
    await cb.answer()



@dp.message(Command("language"))
async def change_language(msg: types.Message):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="English 🇬🇧", callback_data="lang_en"),
            InlineKeyboardButton(text="Русский 🇷🇺", callback_data="lang_ru"),
            InlineKeyboardButton(text="O‘zbek 🇺🇿", callback_data="lang_uz")
        ]
    ])
    await msg.answer("Choose language / Tilni tanlang / Выберите язык:", reply_markup=kb)

@dp.message(Command("help"))
async def show_help(msg: types.Message):
    lang = await get_lang(msg.from_user.id)
    await msg.answer(TEXT["help"][lang])

# ---------------- INCOME ----------------
@dp.message(Command("income"))
async def income_cmd(msg: types.Message):
    await handle_income(msg, msg.text.split()[1:])
    lang = await get_lang(msg.from_user.id)
    parts = msg.text.split()

    if len(parts) != 2:
        await msg.answer(TEXT["invalid_amount"][lang])
        return

    amount = parse_amount(parts[1])
    if not amount:
        await msg.answer(TEXT["invalid_amount"][lang])
        return

    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "UPDATE wallets SET balance = balance + ? WHERE user_id = ?",
            (float(amount), msg.from_user.id)
        )

        await db.execute(
            "INSERT INTO transactions (user_id, amount, type) VALUES (?, ?, 'income')",
            (msg.from_user.id, float(amount))
        )

        await db.commit()  # ✅ commit INSIDE the context

    await msg.answer(TEXT["income_added"][lang].format(amount=amount))

async def handle_income(msg: types.Message, args: list[str]):
    lang = await get_lang(msg.from_user.id)

    if not args:
        await msg.answer(TEXT["invalid_amount"][lang])
        return

    amount = parse_amount(args[0])
    if not amount:
        await msg.answer(TEXT["invalid_amount"][lang])
        return

    category = args[1] if len(args) > 1 else "general"


    async with aiosqlite.connect(DB_NAME) as db:
        cur = await db.execute(
            "SELECT wallet_id FROM wallets WHERE user_id=?",
            (msg.from_user.id,)
        )
        wallet_id = (await cur.fetchone())[0]

        category_id = await get_category_id(db, category, "income")

        await db.execute(
            "UPDATE wallets SET balance = balance + ? WHERE user_id=?",
            (float(amount), msg.from_user.id)
        )

        await db.execute(
            """
            INSERT INTO transactions (user_id, wallet_id, category_id, amount, type)
            VALUES (?, ?, ?, ?, 'income')
            """,
            (msg.from_user.id, wallet_id, category_id, float(amount))
        )

        await db.commit()

    currency = await get_currency(msg.from_user.id)
    await msg.answer(
        TEXT["income_added"][lang].format(
            amount=format_money(float(amount), currency)
        )
    )
#-----------------CONVERT------------------

@dp.message(Command("convert"))
async def convert_currency(msg: types.Message,):
    lang = await get_lang(msg.from_user.id)
    parts = msg.text.split()

    # /convert 100 USD EUR
    if len(parts) != 4:
        await msg.answer(TEXT["convert_usage"][lang])
        return

    _, amount_raw, frm, to = parts
    frm = frm.upper()
    to = to.upper()

    try:
        amount = Decimal(amount_raw)
        if amount <= 0:
            raise ValueError
    except (InvalidOperation, ValueError):
        await msg.answer(TEXT["invalid_amount"][lang])
        return

    rate = await get_exchange_rate(frm, to)
    if rate is None:
        await msg.answer(TEXT["convert_failed"][lang])
        return

    result = (amount * rate).quantize(Decimal("0.01"))

    await msg.answer(
        TEXT["convert_result"][lang].format(
            amount=amount,
            from_cur=frm,
            result=result,
            to_cur=to,
            rate=rate
        )
    )


# ---------------- EXPENSE ----------------

@dp.message(Command("expense"))
async def expense_cmd(msg: types.Message):
    await handle_expense(msg, msg.text.split()[1:])
    lang = await get_lang(msg.from_user.id)
    parts = msg.text.split()

    if len(parts) != 2:
        await msg.answer(TEXT["invalid_amount"][lang])
        return

    amount = parse_amount(parts[1])
    if not amount:
        await msg.answer(TEXT["invalid_amount"][lang])
        return

    balance = await get_balance(msg.from_user.id)
    if balance < amount:
        await msg.answer(TEXT["not_enough"][lang])
        return

    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "UPDATE wallets SET balance = balance - ? WHERE user_id = ?",
            (float(amount), msg.from_user.id)
        )

        await db.execute(
            "INSERT INTO transactions (user_id, amount, type) VALUES (?, ?, 'expense')",
            (msg.from_user.id, float(amount))
        )

        await db.commit()  # ✅ INSIDE

    await msg.answer(TEXT["expense_added"][lang].format(amount=amount))

async def handle_expense(msg: types.Message, args: list[str]):
    lang = await get_lang(msg.from_user.id)

    if not args:
        await msg.answer(TEXT["invalid_amount"][lang])
        return

    amount = parse_amount(args[0])
    if not amount:
        await msg.answer(TEXT["invalid_amount"][lang])
        return

    balance = await get_balance(msg.from_user.id)
    if balance < amount:
        await msg.answer(TEXT["not_enough"][lang])
        return

    category = args[1] if len(args) > 1 else "General"

    async with aiosqlite.connect(DB_NAME) as db:
        cur = await db.execute(
            "SELECT wallet_id FROM wallets WHERE user_id=?",
            (msg.from_user.id,)
        )
        wallet_id = (await cur.fetchone())[0]

        category_id = await get_category_id(db, category, "expense")

        await db.execute(
            "UPDATE wallets SET balance = balance - ? WHERE user_id=?",
            (float(amount), msg.from_user.id)
        )

        await db.execute(
            """
            INSERT INTO transactions (user_id, wallet_id, category_id, amount, type)
            VALUES (?, ?, ?, ?, 'expense')
            """,
            (msg.from_user.id, wallet_id, category_id, float(amount))
        )

        await db.commit()

    currency = await get_currency(msg.from_user.id)
    await msg.answer(
        TEXT["expense_added"][lang].format(
            amount=format_money(float(amount), currency)
        )
    )

#----------------- EXPORT -----------------

@dp.message(Command("export"))
async def export_cmd(msg: types.Message):
    user_id = msg.from_user.id
    lang = await get_lang(user_id)
    currency = await get_currency(user_id)

    async with aiosqlite.connect(DB_NAME) as db:
        cur = await db.execute("""
            SELECT t.created_at, t.type, c.name, t.amount
            FROM transactions t
            JOIN categories c ON c.category_id = t.category_id
            WHERE t.user_id = ?
            ORDER BY t.created_at DESC
        """, (user_id,))
        rows = await cur.fetchall()

    if not rows:
        await msg.answer(TEXT["history_empty"][lang])
        return

    filename = f"history_{user_id}.csv"

    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(CSV_HEADERS.get(lang, CSV_HEADERS["en"]))

        for date, ttype, cat, amount in rows:
            writer.writerow([
                date[:10],
                ttype,
                cat,
                format_money(amount, currency)
            ])

    await msg.answer_document(
        types.FSInputFile(filename),
        caption=TEXT["export_ready"][lang]
    )

    os.remove(filename)
#----------------- SUMMERY ----------------

@dp.message(Command("summary"))
async def summary_cmd(msg: types.Message):
    user_id = msg.from_user.id
    lang = await get_lang(user_id)
    currency = await get_currency(user_id)

    async with aiosqlite.connect(DB_NAME) as db:
        cur = await db.execute("""
            SELECT type, SUM(amount)
            FROM transactions
            WHERE user_id = ?
              AND strftime('%Y-%m', created_at) = strftime('%Y-%m', 'now')
            GROUP BY type
        """, (user_id,))
        rows = await cur.fetchall()

    income = 0
    expense = 0

    for ttype, total in rows:
        if ttype == "income":
            income = total or 0
        elif ttype == "expense":
            expense = total or 0

    net = income - expense

    text = TEXT["summary_month"][lang].format(
        income=format_money(income, currency),
        expense=format_money(expense, currency),
        net=format_money(net, currency)
    )

    await msg.answer(text)


# ---------------- BALANCE ----------------


@dp.message(Command("setcurrency"))
async def setcurrency_cmd(msg: types.Message):
    lang = await get_lang(msg.from_user.id)
    await msg.answer(TEXT["choose_currency"][lang], reply_markup=currency_kb(lang))



@dp.message(Command("balance"))
async def balance_cmd(msg: types.Message):
    lang = await get_lang(msg.from_user.id)
    balance = await get_balance(msg.from_user.id)
    currency = await get_currency(msg.from_user.id)

    text = TEXT["balance"][lang].format(
        amount=format_money(balance, currency)
    )

    async with aiosqlite.connect(DB_NAME) as db:
        cur = await db.execute(
            "SELECT goal_id, name, target_amount, completed FROM goals WHERE user_id=?",
            (msg.from_user.id,)
        )
        goals = await cur.fetchall()

        for goal_id, name, target, completed in goals:
            if balance >= target and not completed:
                await db.execute(
                    "UPDATE goals SET completed=1 WHERE goal_id=? AND user_id=?",
                    (goal_id, msg.from_user.id)
                )
                text += f"\n🎉 {TEXT['goal_completed'][lang].format(name=name)}"

        await db.commit()

    await msg.answer(text)
# ---------------- GOALS ----------------

@dp.message(Command("goal"))
async def create_goal_handler(msg: types.Message, args: list[str]):
    lang = await get_lang(msg.from_user.id)
    currency = await get_currency(msg.from_user.id)

    # Expected: goal_name amount
    if len(args) < 2:
        await msg.answer(TEXT["goal_usage"][lang])
        return

    name = " ".join(args[:-1])
    amount = parse_amount(args[-1])

    if not amount or amount <= 0:
        await msg.answer(TEXT["invalid_amount"][lang])
        return

    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            """
            INSERT INTO goals (user_id, name, target_amount, completed)
            VALUES (?, ?, ?, 0)
            """,
            (msg.from_user.id, name, float(amount))
        )
        await db.commit()

    await msg.answer(
        TEXT["goal_created"][lang].format(
            name=name,
            amount=format_money(amount, currency)
        )
    )


#----------------HISTORY-------------------

def history_filters_kb(lang: str, ttype=None, period=None):
    labels = {
        "en": ["Income ➕", "Expense ➖", "Week ⏳", "Month ⌛", "All 📄"],
        "ru": ["Доход ➕", "Расход ➖", "Неделя ⏳", "Месяц ⌛", "Все 📄"],
        "uz": ["Daromad ➕", "Xarajat ➖", "Hafta ⏳", "Oy ⌛", "Barchasi 📄"]
    }[lang]

    def cd(t=None, p=None):
        return f"hist|{t or ''}|{p or ''}"

    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text=labels[0], callback_data=cd("income", period)),
            InlineKeyboardButton(text=labels[1], callback_data=cd("expense", period))
        ],
        [
            InlineKeyboardButton(text=labels[2], callback_data=cd(ttype, "week")),
            InlineKeyboardButton(text=labels[3], callback_data=cd(ttype, "month"))
        ],
        [
            InlineKeyboardButton(text=labels[4], callback_data="hist|all|all")
        ]
    ])

@dp.message(Command("history"))
async def history_cmd(msg: types.Message):
    lang = await get_lang(msg.from_user.id)

    await msg.answer(
        TEXT["history_title"][lang],
        reply_markup=history_filters_kb(lang)
    )


@dp.callback_query(lambda c: c.data.startswith("hist|"))
async def history_filter_callback(cb: types.CallbackQuery):
    lang = await get_lang(cb.from_user.id)

    _, ttype, period = cb.data.split("|")

    args = []

    if ttype in ("income", "expense"):
        args.append(ttype)

    if period in ("week", "month"):
        args.append(period)

    if cb.data == "hist|all|all":
        args = []

    await history_handler(cb.message, args, cb.from_user.id)
    await cb.answer()


async def history_handler(msg: types.Message,args: list[str] | None = None,user_id: int | None = None):
    if args is None:
        args = []

    if user_id is None:
        user_id = msg.from_user.id

    lang = await get_lang(user_id)
    ttype, category, days = parse_history_filters(args)

    query = """
        SELECT t.amount, t.type, c.name, t.created_at
        FROM transactions t
        JOIN categories c ON c.category_id = t.category_id
        WHERE t.user_id = ?
    """
    params = [user_id]

    if ttype:
        query += " AND t.type = ?"
        params.append(ttype)

    if category:
        query += " AND LOWER(c.name) = LOWER(?)"
        params.append(category)

    if days:
        query += " AND t.created_at >= datetime('now', ?)"
        params.append(f"-{days} days")

    query += " ORDER BY t.created_at DESC LIMIT 20"

    async with aiosqlite.connect(DB_NAME) as db:
        cur = await db.execute(query, params)
        rows = await cur.fetchall()

    if not rows:
        await msg.answer(TEXT["history_none_filtered"][lang])
        return

    currency = await get_currency(user_id)

    text = TEXT["history_filtered"][lang] + "\n\n"

    for amount, ttype, cat, date in rows:
        sign = "+" if ttype == "income" else "-"
        text += TEXT["history_row"][lang].format(
            sign=sign,
            amount=format_money(amount, currency),
            category=cat,
            date=date[:10]
        ) + "\n"

    try:
        await msg.edit_text(
            text,
            reply_markup=history_filters_kb(lang, ttype, "week" if days == 7 else "month" if days == 30 else None)
    )
    except:
        await msg.answer(
            text,
            reply_markup=history_filters_kb(lang, ttype)
    )





#-----------------------------------------------

@dp.message(Command("delete"))
async def delete_goal_handler(msg: types.Message):
    lang = await get_lang(msg.from_user.id)
    parts = msg.text.split()
    if len(parts) != 2:
        await msg.answer(TEXT["invalid_amount"][lang])
        return

    goal_id = parts[1]
    async with aiosqlite.connect(DB_NAME) as db:
        cur = await db.execute("SELECT name FROM goals WHERE goal_id=? AND user_id=?", (goal_id, msg.from_user.id))
        row = await cur.fetchone()
        if not row:
            await msg.answer(TEXT["goal_not_found"][lang])
            return

        name = row[0]
        await db.execute("DELETE FROM goals WHERE goal_id=? AND user_id=?", (goal_id, msg.from_user.id))
        await db.commit()

    await msg.answer(TEXT["goal_deleted"][lang].format(name=name))

@dp.message(Command("goals"))
async def list_goals_handler(msg: types.Message):
    lang = await get_lang(msg.from_user.id)
    async with aiosqlite.connect(DB_NAME) as db:
        cur = await db.execute("SELECT goal_id, name, target_amount, completed FROM goals WHERE user_id=?", (msg.from_user.id,))
        rows = await cur.fetchall()

    if not rows:
        await msg.answer(TEXT["no_goals"][lang])
        return

    text = ""
    for goal_id, name, target, completed in rows:
        status = "✅" if completed else "⏳"
        text += f"{status} #{goal_id} {name}: {target}\n"
    await msg.answer(text)


@dp.message()
async def text_router(msg: types.Message):
    if not msg.text:
        return

    text = msg.text.strip().lower()
    parts = text.split()

    if not parts:
        return

    command = parts[0]
    args = parts[1:]

    if command in ("income", "доход", "daromad"):
        await handle_income(msg, args)
    elif command in ("history", "история", "tarix"):
        await history_cmd(msg,)
    elif command in ("expense", "расход", "xarajat"):
        await handle_expense(msg, args)
    elif command in ("balance", "баланс", "hisob"):
        await balance_cmd(msg)
    elif command in ("goal", "цель", "maqsad"):
        await create_goal_handler(msg, args)
    elif command in ("goals", "цели", "maqsadlar"):
        await list_goals_handler(msg)
    elif command in ("convert", "конверт","конвертировать","перевод", "aylantirish","o'tkazmas"):
        await convert_currency(msg,args)
    elif command in ("help", "помощь", "yordam"):
        await show_help(msg)
    elif command in ("summary", "отчет","отчёт", "hisobot"):
        await monthly_summary(msg)
    elif command in ("export", "экспорт", "yuklash"):
        await export_csv(msg)


# ---------------- MAIN ----------------


async def main():
    await init_db()
    await dp.start_polling(bot)

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())

