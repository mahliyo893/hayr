import logging
from telegram import Update, KeyboardButton, ReplyKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
    ConversationHandler,
)
import re
from functools import wraps

# 1. KONSTANTALAR VA SOZLAMALAR
# ----------------------------------------------------------------------------------
# !!! Eslatma: Quyidagi token va ID ni o'zingizning haqiqiy qiymatlaringiz bilan almashtiring !!!
YOUR_BOT_TOKEN = "8281499983:AAHiVxbOYNrelmdEAcUdwhjAO6fc0CRC-H0"
YOUR_ADMIN_CHAT_ID = 5082354827 # <--- O'Z TELEGRAM ID RAQAMINGIZ

(
    GET_NAME,
    GET_SURNAME,
    GET_PHONE,
    GET_FEEDBACK
) = range(4)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

# 2. YORDAMCHI FUNKSIYALAR VA DEKORATORLAR
# ----------------------------------------------------------------------------------

def format_phone_number(number: str) -> str:
    """Telefon raqamini +998 XX YYY ZZZZ formatiga keltiradi."""
    digits = re.sub(r'\D', '', number)
    
    if len(digits) >= 12 and digits.startswith('998'):
        # +998XXYYYYZZZZ -> +998 XX YYY ZZZZ
        return f"+{digits[:3]} {digits[3:5]} {digits[5:8]} {digits[8:12]}"
    elif len(digits) == 9:
        # Raqam faqat 9 xonali bo'lsa (Masalan: 881071023)
        return f"+998 {digits[:2]} {digits[2:5]} {digits[5:9]}"
    else:
        # Boshqa formatlar uchun shunday qoldiramiz
        return number

def log_text_and_user(func):
    """Foydalanuvchi qanday matn yuborganini logga yozish uchun dekorator."""
    @wraps(func)
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        if update.message and update.message.text:
            text = update.message.text
            user = update.effective_user
            logger.info(f"KELGAN XABAR: {user.full_name} ({user.id}) dan, Matn: '{text}' (uzunlik: {len(text)})")
        return await func(update, context)
    return wrapper

def main_keyboard(is_admin: bool) -> ReplyKeyboardMarkup:
    """Asosiy menuni yaratadi."""
    buttons = [
        [KeyboardButton("👨‍🏫 Teacher"), KeyboardButton("✍️ Tafsiyalar")],
        [KeyboardButton("📚 Uyga Vazifalar")]
    ]
    if is_admin:
        buttons.append([KeyboardButton("🛠️ Admin Panel")])
    
    return ReplyKeyboardMarkup(buttons, resize_keyboard=True)


# 3. HANDLER FUNKSIYALARI
# ----------------------------------------------------------------------------------

@log_text_and_user
async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Botga /start buyrug'i berilganda javob beradi. MarkdownV2 xatosi tuzatildi."""
    user = update.effective_user
    is_admin = user.id == YOUR_ADMIN_CHAT_ID

    # Agar foydalanuvchi suhbatda bo'lsa, uni tozalaymiz
    if context.user_data.get('state') is not None:
         context.user_data.clear()
    
    # MUHIM TUZATISH: Foydalanuvchi ismidagi Markdown belgilarini qochiramiz (escape)
    # va '!' belgisini ham '\!' qilib qochiramiz.
    escaped_first_name = user.first_name.replace('.', '\\.').replace('-', '\\-').replace('_', '\\_').replace('*', '\\*').replace('`', '\\`').replace('[', '\\[')
    
    welcome_message = (
        f"🌟 **Assalomu Aleykum, {escaped_first_name}\\! Xush Kelibsiz\\!** 🌟\n\n"
        f"Sizni **SILVER STUDY ENGLISH** rasmiy telegram botida ko'rib turganimizdan juda mamnunmiz\\. "
        f"Ingliz tili bilimingizni biz bilan birga yangi cho'qqilarga olib chiqing\\!\n\n"
        f"Keling, asosiy menyularimiz bilan tanishaylik 👇"
    )

    await update.message.reply_text(
        welcome_message,
        reply_markup=main_keyboard(is_admin),
        parse_mode="MarkdownV2"
    )

@log_text_and_user
async def teacher_info(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """1-menyu: Ustoz haqidagi ma'lumotlar."""
    logger.info("Teacher info funksiyasi ishga tushdi.")
    
    is_admin = update.effective_user.id == YOUR_ADMIN_CHAT_ID
    
    # MarkdownV2 xatosini tuzatish: Barcha maxsus belgilarni escape qilish
    info_message = (
        "👨‍🏫 **Ustoz Haqida Ma'lumot** 👨‍🏫\n"
        "\\-\\-\\ [Hayotingizni o'zgartiradigan ustoz bilan tanishing] \\-\\-\\ \n\n" 
        "✨ **Ism & Familiya:** Asliddin Xusanov ✨\n"
        "🎓 **Tajriba:** 5 yillik muvaffaqiyatli dars berish tajribasiga ega malakali Ingliz tili o'qituvchisi\\.\n"
        "🏫 **Ish joyi:** Silver Study School \\(rasmiy o'quv markazi\\)\\.\n\n"
        "📍 **Joylashuv:** O'zbekiston, Shoh ko'chasi, 93\\-uy\\. \\(Har doim xizmatingizdamiz\\)\n"
        "📞 **Aloqa uchun telefon:** `+998881071023`\n"
        "💬 **Telegram:** @Asliddin\\_Husanov\n\n"
        "\\_Bizning darslarimiz bilan sizning kelajagingiz yorqin\\! Boshqa savollaringiz bo'lsa, yozib qoldiring\\!\\_"
    )

    await update.message.reply_text(
        info_message,
        parse_mode="MarkdownV2",
        reply_markup=main_keyboard(is_admin) 
    )

# --- TAFTSIYALAR (Conversation Handler) QISMI ---

@log_text_and_user
async def start_feedback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """2-menyu: Tafsiyalar jarayonini boshlaydi."""
    await update.message.reply_text(
        "📝 **Fikr va Tavsiyalar Bo'limi** 📝\n\n"
        "Sizning fikringiz biz uchun oltindan qimmat\\! ✨\n\n" 
        "Iltimos, avval **To'liq Ismingizni** kiriting \\(Masalan: *Ali*\\):", 
        parse_mode="MarkdownV2"
    )
    return GET_NAME

@log_text_and_user
async def get_name(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Foydalanuvchining ismini oladi va familiya so'raydi. f-string xatosi tuzatildi."""
    context.user_data['name'] = update.message.text
    
    # Sintaksis xatosini oldini olish uchun ismni alohida escape qilamiz
    escaped_name = update.message.text.replace('_', '\\_').replace('*', '\\*').replace('[', '\\[').replace(']', '\\]').replace('`', '\\`')
    
    await update.message.reply_text(
        f"Ajoyib, {escaped_name}\\! Endi iltimos, **Familyangizni** kiriting:", 
        parse_mode="MarkdownV2"
    )
    return GET_SURNAME

@log_text_and_user
async def get_surname(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Foydalanuvchining familiyasini oladi va telefon raqamini so'raydi."""
    context.user_data['surname'] = update.message.text
    
    contact_button = [[KeyboardButton("📞 Telefon Raqamimni Yuborish", request_contact=True)]]
    contact_markup = ReplyKeyboardMarkup(contact_button, resize_keyboard=True, one_time_keyboard=True)

    message = (
        "Telefon raqamiga keldik\\! 📞\n\n" 
        "Iltimos, **Telefon raqamingizni** kiriting \\(Masalan: `+998xxxyyyzzzz`\\) " 
        "yoki pastdagi tugma orqali osongina yuboring:"
    )
    
    await update.message.reply_text(message, reply_markup=contact_markup, parse_mode="MarkdownV2")
    return GET_PHONE

@log_text_and_user
async def get_phone(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Foydalanuvchining telefon raqamini oladi va fikr/tavsiya so'raydi."""
    if update.message.contact:
        phone_raw = update.message.contact.phone_number
    else:
        phone_raw = update.message.text
        
    context.user_data['phone'] = phone_raw

    message = (
        "Barcha ma'lumotlar saqlandi\\! Tayyormisiz\\? 🎉\n\n" 
        "Endi bemalol o'z **fikr, mulohaza va tavsiyalaringizni** yozib qoldirishingiz mumkin\\. " 
        "Biz barchasini diqqat bilan ko'rib chiqamiz\\. Muvaffaqiyat tilaymiz\\! ✍️" 
    )
    
    await update.message.reply_text(message, reply_markup=main_keyboard(update.effective_user.id == YOUR_ADMIN_CHAT_ID), parse_mode="MarkdownV2")
    return GET_FEEDBACK

@log_text_and_user
async def receive_feedback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Fikr/tavsiyani oladi, adminga yuboradi va jarayonni tugatadi. f-string xatosi tuzatildi."""
    feedback_text = update.message.text
    user_data = context.user_data
    
    formatted_phone = format_phone_number(user_data.get('phone', 'Kiritilmagan'))
    unknown_name = "Noma" + "'" + "lum"
    
    # Matnni to'g'ri escape qilish
    escaped_feedback = feedback_text.replace('.', '\\.').replace('-', '\\-').replace('!', '\\!').replace('(', '\\(').replace(')', '\\)').replace('_', '\\_').replace('*', '\\*').replace('`', '\\`').replace('[', '\\[')

    # Sintaksis xatosini oldini olish uchun ism va familiyani alohida escape qilamiz
    escaped_name = user_data.get('name', unknown_name).replace('.', '\\.').replace('-', '\\-').replace('_', '\\_')
    escaped_surname = user_data.get('surname', unknown_name).replace('.', '\\.').replace('-', '\\-').replace('_', '\\_')
    
    admin_message = (
        "📢 **YANGI TAFSIYA KELDI\\!** 📢\n"
        
        f"👤 **Foydalanuvchi:** {escaped_name} {escaped_surname}\n" 
        f"📞 **Aloqa Raqami:** `{formatted_phone}`\n"
        
        
        f"💬 **Tavsiya/Fikr Matni:**\n\n"
        f"_{escaped_feedback}_" 
    )
    
    # Adminga xabar yuborish
    try:
        await context.bot.send_message(
            chat_id=YOUR_ADMIN_CHAT_ID,
            text=admin_message,
            parse_mode="MarkdownV2"
        )
    except Exception as e:
        logger.error(f"Admin xabarini yuborishda xato: {e}")
        # Agar xato bo'lsa, oddiy matn sifatida yuborish
        await context.bot.send_message(
            chat_id=YOUR_ADMIN_CHAT_ID,
            text=f"Xato tufayli yuborilmadi: (Matn) {admin_message}", 
        )

    # Foydalanuvchiga tasdiqlash xabari
    await update.message.reply_text(
        "✅ **A'LO ISH\\!** Tavsiyangiz bizga muvaffaqiyatli yetib bordi\\. Fikrlaringiz uchun katta rahmat\\! 🎉",
        reply_markup=main_keyboard(update.effective_user.id == YOUR_ADMIN_CHAT_ID),
        parse_mode="MarkdownV2"
    )
    
    context.user_data.clear()
    
    return ConversationHandler.END

@log_text_and_user
async def cancel_conversation(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Suhbatni bekor qilish."""
    # Agar /start buyrug'i kelgan bo'lsa, start_command ni chaqiramiz
    if update.message and update.message.text == '/start':
        await start_command(update, context)
    else:
        # Menyudan kelgan har qanday tugma suhbatni bekor qilib, asosiy menyuga olib chiqadi
        await update.message.reply_text(
            'Suhbat bekor qilindi\\.', reply_markup=main_keyboard(update.effective_user.id == YOUR_ADMIN_CHAT_ID), parse_mode="MarkdownV2"
        )
    context.user_data.clear()
    return ConversationHandler.END

# --- UYGA VAZIFALAR QISMI ---

@log_text_and_user
async def homework_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """3-menyu: Uyga Vazifalar yuborish haqida ma'lumot beradi."""
    message = (
        "📖 **Uyga Vazifalarni Yuborish** 🚀\n"
        "\\-\\-\\ [Vazifangizni tekshiruvga yuboring] \\-\\-\\ \n\n"
        "Hurmatli o'quvchi, tayyorlagan vazifalaringizni shu yerga yuborishingiz mumkin\\. "
        "Iltimos, vazifangizni **rasm**, **video** yoki **hujjat \\(PDF/DOCX\\)** shaklida yuboring\\. "
        "Ustoz uni tezda tekshirib, albatta fikr bildiradi\\!\n\n"
        "**Hozir yuborishingiz mumkin\\!** 👇"
    )
    await update.message.reply_text(message, parse_mode="MarkdownV2")

@log_text_and_user
async def receive_homework(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Foydalanuvchidan kelgan har qanday hujjat/rasm/videoni adminga yuboradi."""
    
    if not (update.message.photo or update.message.video or update.message.document):
        return

    user = update.effective_user
    
    # Captionni escape qilish
    caption = update.message.caption if update.message.caption else "Izoh kiritilmagan\\."
    escaped_caption = caption.replace('.', '\\.').replace('-', '\\-').replace('!', '\\!').replace('(', '\\(').replace(')', '\\)').replace('_', '\\_').replace('*', '\\*').replace('`', '\\`').replace('[', '\\[')
    
    # User ma'lumotlarini escape qilish
    user_full_name = user.full_name.replace('.', '\\.').replace('-', '\\-').replace('_', '\\_')
    user_username = user.username.replace('.', '\\.').replace('-', '\\-').replace('_', '\\_') if user.username else 'username yoq'

    admin_caption = (
        f"🏠 **Yangi Uyga Vazifa\\!** 🧑‍🎓\n"
        f"**Kimdan:** {user_full_name} \\(@{user_username}\\)\n"
        f"**ID:** `{user.id}`\n\n"
        f"**O'quvchi Izohi:** _{escaped_caption}_"
    )

    # Adminga yuborish jarayoni
    try:
        if update.message.photo:
            file_id = update.message.photo[-1].file_id
            send_method = context.bot.send_photo
            file_key = 'photo'
        elif update.message.video:
            file_id = update.message.video.file_id
            send_method = context.bot.send_video
            file_key = 'video'
        elif update.message.document:
            file_id = update.message.document.file_id
            send_method = context.bot.send_document
            file_key = 'document'
        else:
            return 

        await send_method(
            chat_id=YOUR_ADMIN_CHAT_ID,
            **{file_key: file_id},
            caption=admin_caption,
            parse_mode="MarkdownV2"
        )
        
        await update.message.reply_text(
            "✅ **Ajoyib\\!** Uyga vazifangiz ustozga muvaffaqiyatli yuborildi\\. Tekshirilishini kuting\\. Rahmat\\! 🥳",
            parse_mode="MarkdownV2"
        )
        
    except Exception as e:
        logger.error(f"Uyga vazifani adminga yuborishda xato: {e}")
        await update.message.reply_text(
            "❌ **Kechirasiz**, vazifani yuborishda kutilmagan xato yuz berdi\\. Iltimos, boshqa formatda urinib ko'ring\\.",
            parse_mode="MarkdownV2"
        )

# --- ADMIN PANEL QISMI ---

@log_text_and_user
async def admin_panel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """4-menyu: Admin Panelini ko'rsatadi."""
    if update.effective_user.id != YOUR_ADMIN_CHAT_ID:
        await update.message.reply_text("⛔ **Siz Admin emassiz\\!** Bu funksiyadan foydalana olmaysiz\\.", parse_mode="MarkdownV2")
        return

    message = (
        "👑 **Admin Paneliga Xush Kelibsiz\\!** 👑\n\n"
        "Bu panel orqali siz o'quvchilarga **istalgan turdagi** \\(matn, rasm, video, hujjat\\) ma'lumotni yuborishingiz mumkin\\. "
        "Yubormoqchi bo'lgan ma'lumotingizni shu yerga tashlang\\. 👇"
    )
    
    await update.message.reply_text(message, parse_mode="MarkdownV2")

@log_text_and_user
async def receive_admin_content(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Admin yuborgan kontentni qabul qiladi."""
    if update.effective_user.id != YOUR_ADMIN_CHAT_ID:
        return

    await update.message.reply_text(
        "✅ **Kontent qabul qilindi\\.** Barcha o'quvchilarga yuborish funksiyasi keyinchalik qo'shilishi mumkin\\. "
        "Hozircha, bu xabar faqat sizda qoladi\\.",
        reply_markup=main_keyboard(True),
        parse_mode="MarkdownV2"
    )


# 4. BOTNI ISHGA TUSHIRISH
# ----------------------------------------------------------------------------------

def main() -> None:
    """Botni o'rnatadi va ishga tushiradi."""
    
    application = Application.builder().token(YOUR_BOT_TOKEN).build()

    # 1. Buyruqlar (Commands) - Har doim birinchi turishi tavsiya etiladi
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("cancel", cancel_conversation))
    
    # 2. Tafsiyalar (Conversation Handler)
    feedback_conv_handler = ConversationHandler(
        entry_points=[MessageHandler(filters.Regex("^✍️ Tafsiyalar$"), start_feedback)],
        states={
            GET_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_name)],
            GET_SURNAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_surname)],
            GET_PHONE: [MessageHandler(filters.TEXT & ~filters.COMMAND | filters.CONTACT, get_phone)], 
            GET_FEEDBACK: [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_feedback)],
        },
        # Agar suhbat ichida /start yoki menyu tugmalari bosilsa, bekor qilishga olib keladi
        fallbacks=[
            CommandHandler("start", cancel_conversation), 
            CommandHandler("cancel", cancel_conversation), 
            MessageHandler(
                filters.Regex("^(👨‍🏫 Teacher|📚 Uyga Vazifalar|🛠️ Admin Panel)$"), 
                cancel_conversation
            ),
        ],
    )
    application.add_handler(feedback_conv_handler)
    
    # 3. Asosiy menular
    application.add_handler(MessageHandler(filters.Regex("^👨‍🏫 Teacher$"), teacher_info))
    application.add_handler(MessageHandler(filters.Regex("^📚 Uyga Vazifalar$"), homework_start))
    application.add_handler(MessageHandler(filters.Regex("^🛠️ Admin Panel$"), admin_panel))
    
    # 4. Uyga vazifani qabul qilish (Matn bo'lmagan fayllarni tinglaydi)
    application.add_handler(MessageHandler(filters.PHOTO | filters.VIDEO | filters.Document.ALL, receive_homework))

    # 5. Admin panelidagi kontentni qabul qilish
    application.add_handler(MessageHandler(filters.ALL & filters.Chat(YOUR_ADMIN_CHAT_ID), receive_admin_content))
    
    # Botni doimiy eshitish rejimiga qo'yish
    logger.info("Bot ishga tushdi...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()