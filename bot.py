import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes

# ═══════════════════════════════════════════════════════════
# KONFIGURASIYA
# ═══════════════════════════════════════════════════════════

ADMIN_ID = 6641510142
BOT_TOKEN = "8398877131:AAEH3qTIUkHety17bJ0uTXveM7wupljejvw"
CARD_NUMBER = "4073 4200 4267 9740"
CARD_OWNER = "Ro'zmamatov Shaxriyor"
PRODUCT_PRICE = 79000
PREMIUM_DISCOUNT = 0.30  # 30% chegirma

# Mahsulotlar
PRODUCT_UZ_FILE_ID = "BQACAgIAAxkBAAMDaTW8UW5NJn3Wep53Z8hCK7J4Tm4AAlOaAAISPrFJhHTdHBm2XI02BA"
PRODUCT_EN_FILE_ID = "BQACAgIAAxkBAAMFaTW8aUfvY_Rq2kP4HItew73SII4AAk6aAAISPrFJYDBWtp3PFlM2BA"

# ═══════════════════════════════════════════════════════════

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Foydalanuvchi ma'lumotlari
user_data = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Start buyrug'i - Til tanlash"""
    user = update.effective_user
    user_id = user.id
    
    # Premium tekshirish
    try:
        chat = await context.bot.get_chat(user_id)
        is_premium = getattr(chat, 'is_premium', False)
    except:
        is_premium = False
    
    # Foydalanuvchi ma'lumotlarini saqlash
    if user_id not in user_data:
        user_data[user_id] = {
            'is_premium': is_premium,
            'language': None,
            'price': PRODUCT_PRICE,
            'paid': False,
            'username': user.username or 'N/A',
            'first_name': user.first_name
        }
    
    # Til tanlash tugmalari
    keyboard = [
        [
            InlineKeyboardButton("🇺🇿 O'zbekcha", callback_data="lang_uz"),
            InlineKeyboardButton("🇬🇧 English", callback_data="lang_en")
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    welcome_text = (
        "🎯 **Digital Product Bot**ga xush kelibsiz!\n"
        "🎯 Welcome to **Digital Product Bot**!\n\n"
        "🌐 Tilni tanlang / Choose language:"
    )
    
    await update.message.reply_text(
        welcome_text,
        parse_mode='Markdown',
        reply_markup=reply_markup
    )

async def language_selected(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Til tanlanganda"""
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    lang = query.data.split('_')[1]  # uz yoki en
    
    # Ma'lumotlarni yangilash
    user_data[user_id]['language'] = lang
    
    # Narxni hisoblash
    is_premium = user_data[user_id]['is_premium']
    final_price = PRODUCT_PRICE
    
    if is_premium:
        final_price = int(PRODUCT_PRICE * (1 - PREMIUM_DISCOUNT))
        user_data[user_id]['price'] = final_price
    
    # Mahsulot tavsifi
    if lang == 'uz':
        premium_badge = '⭐️ **Siz Premium foydalanuvchisiz!**' if is_premium else ''
        price_line = f'💵 **Sizning narxingiz:** **{final_price:,} som** (30% chegirma!)' if is_premium else f'💵 **Narx:** **{final_price:,} som**'
        
        product_text = f"""
🎯 **Digital Mahsulot**

📦 **Mahsulot haqida:**
• Premium raqamli kontent
• Darhol avtomatik yetkazib berish
• To'liq qo'llab-quvvatlash

{premium_badge}

💰 **Narx:** ~~{PRODUCT_PRICE:,}~~ som
{price_line}

Xarid qilish uchun pastdagi tugmani bosing 👇
"""
        buy_button = "💎 Sotib olish"
    else:
        premium_badge = '⭐️ **You are a Premium user!**' if is_premium else ''
        price_line = f'💵 **Your price:** **{final_price:,} UZS** (30% discount!)' if is_premium else f'💵 **Price:** **{final_price:,} UZS**'
        
        product_text = f"""
🎯 **Digital Product**

📦 **About the product:**
• Premium digital content
• Instant automatic delivery
• Full support

{premium_badge}

💰 **Price:** ~~{PRODUCT_PRICE:,}~~ UZS
{price_line}

Click the button below to purchase 👇
"""
        buy_button = "💎 Buy Now"
    
    keyboard = [[InlineKeyboardButton(buy_button, callback_data="buy")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(
        product_text,
        parse_mode='Markdown',
        reply_markup=reply_markup
    )

async def buy_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Sotib olish tugmasi bosilganda"""
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    
    if user_id not in user_data or not user_data[user_id]['language']:
        await query.message.reply_text("❌ Iltimos /start bosing")
        return
    
    if user_data[user_id]['paid']:
        lang = user_data[user_id]['language']
        if lang == 'uz':
            await query.message.reply_text("✅ Siz allaqachon mahsulotni oldingiz!")
        else:
            await query.message.reply_text("✅ You already received the product!")
        return
    
    price = user_data[user_id]['price']
    lang = user_data[user_id]['language']
    
    # To'lov ma'lumotlari
    card_display = CARD_NUMBER  # Oddiy text sifatida
    
    if lang == 'uz':
        payment_text = (
            "💳 <b>TO'LOV QILISH</b>\n\n"
            f"💵 <b>To'lov summasi:</b> {price:,} som\n\n"
            f"📋 <b>Karta raqami:</b>\n"
            f"<code>{card_display}</code>\n"
            f"(Nusxa olish uchun bosing)\n\n"
            f"👤 <b>Karta egasi:</b> {CARD_OWNER}\n\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"📝 <b>QO'LLANMA:</b>\n\n"
            f"1️⃣ Yuqoridagi kartaga <b>{price:,} som</b> o'tkazing\n\n"
            f"2️⃣ To'lov cheki/screenshotini bu yerga yuboring\n\n"
            f"3️⃣ Admin tasdiqlashi bilan mahsulot <b>avtomatik</b> keladi!\n\n"
            f"━━━━━━━━━━━━━━━━━━━━\n\n"
            f"⚠️ <b>Muhim:</b> Faqat to'g'ri summani yuboring!\n"
            f"❓ Yordam: @Rozmamatov_Shaxriyor"
        )
        button_text = "✅ To'lov qildim"
    else:
        payment_text = (
            "💳 <b>PAYMENT</b>\n\n"
            f"💵 <b>Amount:</b> {price:,} UZS\n\n"
            f"📋 <b>Card number:</b>\n"
            f"<code>{card_display}</code>\n"
            f"(Click to copy)\n\n"
            f"👤 <b>Cardholder:</b> {CARD_OWNER}\n\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"📝 <b>INSTRUCTIONS:</b>\n\n"
            f"1️⃣ Transfer <b>{price:,} UZS</b> to the card above\n\n"
            f"2️⃣ Send payment receipt/screenshot here\n\n"
            f"3️⃣ Product will be delivered <b>automatically</b> after admin approval!\n\n"
            f"━━━━━━━━━━━━━━━━━━━━\n\n"
            f"⚠️ <b>Important:</b> Send exact amount only!\n"
            f"❓ Support: @Rozmamatov_Shaxriyor"
        )
        button_text = "✅ I paid"
    
    keyboard = [[InlineKeyboardButton(button_text, callback_data="paid")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.message.reply_text(
        payment_text,
        parse_mode='HTML',
        reply_markup=reply_markup
    )

async def paid_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """To'lov qilindi tugmasi bosilganda"""
    query = update.callback_query
    await query.answer()
    
    lang = user_data.get(query.from_user.id, {}).get('language', 'uz')
    
    if lang == 'uz':
        text = "📸 Iltimos to'lov cheki yoki screenshotini yuboring.\n\nAdmin tekshirgandan so'ng mahsulot avtomatik yetib keladi."
    else:
        text = "📸 Please send payment receipt or screenshot.\n\nProduct will be delivered automatically after admin verification."
    
    await query.message.reply_text(text)

async def handle_payment_proof(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """To'lov cheki yuborilganda"""
    user = update.effective_user
    user_id = user.id
    
    if user_id not in user_data or not user_data[user_id]['language']:
        await update.message.reply_text("❌ Iltimos /start bosing")
        return
    
    if user_data[user_id]['paid']:
        lang = user_data[user_id]['language']
        if lang == 'uz':
            await update.message.reply_text("✅ Siz allaqachon to'lov qilgansiz!")
        else:
            await update.message.reply_text("✅ You already paid!")
        return
    
    price = user_data[user_id]['price']
    is_premium = user_data[user_id]['is_premium']
    lang = user_data[user_id]['language']
    
    # Admin uchun tugmalar
    keyboard = [
        [
            InlineKeyboardButton("✅ Tasdiqlash", callback_data=f"approve_{user_id}"),
            InlineKeyboardButton("❌ Rad etish", callback_data=f"reject_{user_id}")
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    lang_display = '🇺🇿 Ozbek' if lang == 'uz' else '🇬🇧 English'
    premium_display = '⭐️ <b>Premium:</b> Ha' if is_premium else '📊 <b>Premium:</b> Yoq'
    username_display = f"@{user.username}" if user.username else 'Mavjud emas'
    
    admin_text = (
        "🔔 <b>YANGI TO'LOV CHEKI!</b>\n\n"
        f"👤 <b>Ism:</b> {user.first_name}\n"
        f"🆔 <b>ID:</b> <code>{user_id}</code>\n"
        f"📱 <b>Username:</b> {username_display}\n"
        f"🌐 <b>Til:</b> {lang_display}\n\n"
        f"💰 <b>Summa:</b> {price:,} som\n"
        f"{premium_display}\n\n"
        f"<b>To'lov chekini tekshiring va tasdiqlang:</b>"
    )
    
    try:
        if update.message.photo:
            await context.bot.send_photo(
                chat_id=ADMIN_ID,
                photo=update.message.photo[-1].file_id,
                caption=admin_text,
                parse_mode='HTML',
                reply_markup=reply_markup
            )
        elif update.message.document:
            await context.bot.send_document(
                chat_id=ADMIN_ID,
                document=update.message.document.file_id,
                caption=admin_text,
                parse_mode='HTML',
                reply_markup=reply_markup
            )
        else:
            lang = user_data[user_id]['language']
            if lang == 'uz':
                await update.message.reply_text("❌ Iltimos rasm yoki fayl yuboring!")
            else:
                await update.message.reply_text("❌ Please send image or file!")
            return
        
        # Foydalanuvchiga tasdiq
        if lang == 'uz':
            confirm_text = (
                "✅ <b>Chek qabul qilindi!</b>\n\n"
                "⏳ Admin tekshirmoqda...\n"
                "📦 Tasdiqlanishi bilan mahsulot avtomatik keladi!\n\n"
                "<i>Odatda 1-5 daqiqa ichida...</i>"
            )
        else:
            confirm_text = (
                "✅ <b>Receipt received!</b>\n\n"
                "⏳ Admin is checking...\n"
                "📦 Product will be delivered automatically after approval!\n\n"
                "<i>Usually within 1-5 minutes...</i>"
            )
        
        await update.message.reply_text(confirm_text, parse_mode='HTML')
        
    except Exception as e:
        logger.error(f"Xato: {e}")
        await update.message.reply_text("❌ Xatolik yuz berdi. Qayta urinib ko'ring.")

async def admin_decision(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Admin qarori"""
    query = update.callback_query
    
    if query.from_user.id != ADMIN_ID:
        await query.answer("❌ Siz admin emassiz!", show_alert=True)
        return
    
    try:
        action, target_user_id = query.data.split('_')
        target_user_id = int(target_user_id)
    except:
        await query.answer("❌ Noto'g'ri ma'lumot", show_alert=True)
        return
    
    if action == "approve":
        # To'lovni tasdiqlash
        if target_user_id in user_data:
            user_data[target_user_id]['paid'] = True
            lang = user_data[target_user_id]['language']
            
            # To'g'ri tilni tanlash
            if lang == 'uz':
                file_id = PRODUCT_UZ_FILE_ID
                caption = (
                    "🎉 <b>To'lovingiz tasdiqlandi!</b>\n\n"
                    "📦 Mana sizning mahsulotingiz!\n\n"
                    "✅ Xaridingiz uchun rahmat!\n"
                    "❓ Savol bo'lsa: @Rozmamatov_Shaxriyor"
                )
            else:
                file_id = PRODUCT_EN_FILE_ID
                caption = (
                    "🎉 <b>Payment confirmed!</b>\n\n"
                    "📦 Here is your product!\n\n"
                    "✅ Thank you for your purchase!\n"
                    "❓ Questions: @Rozmamatov_Shaxriyor"
                )
        else:
            await query.answer("❌ Foydalanuvchi topilmadi", show_alert=True)
            return
        
        # Mahsulotni yuborish
        try:
            await context.bot.send_document(
                chat_id=target_user_id,
                document=file_id,
                caption=caption,
                parse_mode='HTML'
            )
            
            # Adminга tasdiqlash - caption'ni to'liq qayta yozish
            original_caption = query.message.caption if query.message.caption else ""
            new_caption = original_caption + "\n\n✅ <b>TASDIQLANDI VA YUBORILDI!</b>"
            
            await query.edit_message_caption(
                caption=new_caption,
                parse_mode='HTML'
            )
            await query.answer("✅ Mahsulot yuborildi!", show_alert=True)
            
        except Exception as e:
            logger.error(f"Mahsulot yuborishda xato: {e}")
            await query.answer(f"❌ Xato: {str(e)}", show_alert=True)
            
    elif action == "reject":
        # Rad etish
        lang = user_data.get(target_user_id, {}).get('language', 'uz')
        
        if lang == 'uz':
            reject_text = (
                "❌ <b>To'lovingiz tasdiqlanmadi.</b>\n\n"
                "Sabab: To'lov summasi noto'g'ri yoki chek aniq emas.\n\n"
                "📞 Aloqa: @Rozmamatov_Shaxriyor"
            )
        else:
            reject_text = (
                "❌ <b>Payment not confirmed.</b>\n\n"
                "Reason: Incorrect amount or unclear receipt.\n\n"
                "📞 Contact: @Rozmamatov_Shaxriyor"
            )
        
        await context.bot.send_message(
            chat_id=target_user_id,
            text=reject_text,
            parse_mode='HTML'
        )
        
        await query.edit_message_caption(
            caption=query.message.caption + "\n\n❌ <b>RAD ETILDI</b>",
            parse_mode='HTML'
        )
        await query.answer("❌ Rad etildi", show_alert=True)

async def admin_stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Admin statistika"""
    if update.effective_user.id != ADMIN_ID:
        return
    
    total = len(user_data)
    paid = sum(1 for u in user_data.values() if u['paid'])
    premium = sum(1 for u in user_data.values() if u['is_premium'])
    uz_users = sum(1 for u in user_data.values() if u.get('language') == 'uz')
    en_users = sum(1 for u in user_data.values() if u.get('language') == 'en')
    
    revenue = sum(u['price'] for u in user_data.values() if u['paid'])
    
    stats = f"""
📊 <b>BOT STATISTIKASI</b>

👥 Jami foydalanuvchilar: {total}
✅ Sotilgan mahsulotlar: {paid}
⭐️ Premium foydalanuvchilar: {premium}

🌐 Til bo'yicha:
   🇺🇿 O'zbek: {uz_users}
   🇬🇧 Ingliz: {en_users}

💰 Jami daromad: {revenue:,} som
📈 Konversiya: {(paid/total*100 if total > 0 else 0):.1f}%
"""
    
    await update.message.reply_text(stats, parse_mode='HTML')

def main():
    """Botni ishga tushirish"""
    logger.info("Bot ishga tushmoqda...")
    
    app = Application.builder().token(BOT_TOKEN).build()
    
    # Handlerlar
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("stats", admin_stats))
    app.add_handler(CallbackQueryHandler(language_selected, pattern="^lang_"))
    app.add_handler(CallbackQueryHandler(buy_handler, pattern="^buy$"))
    app.add_handler(CallbackQueryHandler(paid_handler, pattern="^paid$"))
    app.add_handler(CallbackQueryHandler(admin_decision, pattern="^(approve|reject)_"))
    app.add_handler(MessageHandler(filters.PHOTO | filters.Document.ALL, handle_payment_proof))
    
    logger.info("✅ Bot ishga tushdi!")
    logger.info("🤖 Bot username: https://t.me/SIZNING_BOT_USERNAME")
    print("\n" + "="*50)
    print("🎉 BOT MUVAFFAQIYATLI ISHGA TUSHDI!")
    print("="*50)
    print("📱 Telegram'da botingizga /start yozing")
    print("👨‍💼 Admin buyruqlari:")
    print("   /stats - Statistika ko'rish")
    print("\n⏹  To'xtatish: Ctrl+C\n")
    
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()