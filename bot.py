from aiogram import Bot, Dispatcher, types, executor
from PIL import Image, ImageDraw, ImageFont
import os
import requests

TOKEN = "YOUR_TOKEN_HERE"

bot = Bot(token=TOKEN)
dp = Dispatcher(bot)

@dp.message_handler(commands=['start'])
async def start_cmd(message: types.Message):
    await message.answer("Привіт! Я AI Мемогенератор 😎\nНапиши фразу для мему або напиши /image і тему для зображення.")

@dp.message_handler(commands=['image'])
async def generate_image(message: types.Message):
    prompt = message.get_args()
    if not prompt:
        await message.reply("Напиши тему після /image, наприклад: /image кіт в космосі")
        return

    await message.reply("Генерую зображення, зачекай...")

    # AI генерація через DALL·E mini (Craiyon API)
    url = f"https://api.craiyon.com/generate"
    res = requests.post(url, json={"prompt": prompt})
    if res.status_code == 200:
        data = res.json()
        if 'images' in data:
            img_data = data['images'][0]
            img_bytes = bytes.fromhex(img_data)
            with open("ai_image.png", "wb") as f:
                f.write(img_bytes)
            with open("ai_image.png", "rb") as f:
                await message.reply_photo(f, caption="Ось твоє AI-зображення 🧠")
            os.remove("ai_image.png")
        else:
            await message.reply("Не вдалося згенерувати зображення 😕")
    else:
        await message.reply("Сталася помилка при запиті до AI-сервісу.")

@dp.message_handler()
async def generate_meme(message: types.Message):
    text = message.text
    template_path = "template.jpg"
    img = Image.open(template_path)
    draw = ImageDraw.Draw(img)
    font = ImageFont.truetype("arial.ttf", size=30)

    W, H = img.size
    w, h = draw.textsize(text, font=font)
    draw.text(((W - w) / 2, H - h - 10), text, font=font, fill="white")

    out_path = f"meme_{message.from_user.id}.jpg"
    img.save(out_path)

    with open(out_path, 'rb') as photo:
        await message.answer_photo(photo)

    os.remove(out_path)

if __name__ == '__main__':
    executor.start_polling(dp)
