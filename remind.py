from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler, MessageHandler, filters
from config import TOKEN  # Ավելացրու այս տողը

# Այնուհետև, երբ օգտագործում ես TOKEN-ը, այն արդեն հասանելի կլինի
if __name__ == '__main__':
    application = ApplicationBuilder().token(TOKEN).build()
    
    # 2. Բոտի կառուցումը՝ օգտագործելով թոքենը
    application = ApplicationBuilder().token(MY_TOKEN).build()
    
    # 3. Հրամանների ավելացումը
    application.add_handler(CommandHandler('start', start))
    application.add_handler(CommandHandler('list', show_tasks))
    application.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), save_task))
    
    # 4. Բոտի գործարկումը
    print("Բոտը աշխատում է...")
    application.run_polling()