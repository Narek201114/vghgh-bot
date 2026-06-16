import asyncio
import os
import logging
from telegram.ext import ApplicationBuilder, CommandHandler

# Կարգավորում ենք լոգերը, որպեսզի տեսնենք՝ ինչ է կատարվում սերվերում
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# Կարդում ենք թոքենը միջավայրից (Render-ի settings-ից)
TOKEN = os.environ.get("TOKEN")

async def start(update, context):
    await update.message.reply_text("Ողջո՛ւյն։ Ես աշխատում եմ ամպում (Render)։ Գրիր /remind [վայրկյան] [տեքստ] հիշեցում ստանալու համար։")

async def remind(update, context):
    try:
        # Ստուգում ենք՝ արդյոք տրվել են անհրաժեշտ պարամետրերը
        if not context.args:
            raise ValueError
            
        seconds = int(context.args[0])
        text = " ".join(context.args[1:])
        
        await update.message.reply_text(f"Լավ, կհիշեցնեմ {seconds} վայրկյանից։")
        
        # Ասինխրոն սպասում ֆոնին
        await asyncio.sleep(seconds)
        await update.message.reply_text(f"Հիշեցում՝ {text}")
    except:
        await update.message.reply_text("Սխալ ձևաչափ։ Գրիր այսպես՝ /remind 10 Հանդիպում")

if __name__ == '__main__':
    if not TOKEN:
        print("Սխալ՝ TOKEN-ը գտնված չէ միջավայրում (environment variables)։")
    else:
        application = ApplicationBuilder().token(TOKEN).build()
        
        application.add_handler(CommandHandler('start', start))
        application.add_handler(CommandHandler('remind', remind))
        
        print("Բոտը աշխատում է...")
        application.run_polling()
