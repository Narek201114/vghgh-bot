import asyncio
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters
from config import TOKEN

# Ֆունկցիա /start հրամանի համար
async def start(update, context):
    await update.message.reply_text("Ողջո՛ւյն։ Ես քո բոտն եմ։ Գրիր /remind [վայրկյան] [տեքստ] հիշեցում ստանալու համար։")

# Ֆունկցիա հիշեցումների համար
async def remind(update, context):
    try:
        seconds = int(context.args[0])
        text = " ".join(context.args[1:])
        
        await update.message.reply_text(f"Լավ, կհիշեցնեմ {seconds} վայրկյանից։")
        
        # Սպասում ենք ֆոնին
        await asyncio.sleep(seconds)
        await update.message.reply_text(f"Հիշեցում՝ {text}")
    except:
        await update.message.reply_text("Սխալ ձևաչափ։ Գրիր այսպես՝ /remind 10 Հանդիպում")

if __name__ == '__main__':
    # Բոտի գործարկում
    application = ApplicationBuilder().token(TOKEN).build()
    
    application.add_handler(CommandHandler('start', start))
    application.add_handler(CommandHandler('remind', remind))
    
    print("Բոտը աշխատում է...")
    application.run_polling()
