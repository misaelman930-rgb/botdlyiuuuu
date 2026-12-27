import asyncio
import os
import discord
from discord.ext import commands

TOKEN = os.environ["DISCORD_TOKEN"]

# Символы шрифта. Кириллица взята из образца, латиница подобрана под мелкокапительный стиль.
FONT = {
    # латиница
    'a': 'ᴀ', 'b': 'ʙ', 'c': 'ᴄ', 'd': 'ᴅ', 'e': 'ᴇ', 'f': 'ꜰ', 'g': 'ɢ', 'h': 'ʜ',
    'i': 'ɪ', 'j': 'ᴊ', 'k': 'ᴋ', 'l': 'ʟ', 'm': 'ᴍ', 'n': 'ɴ', 'o': 'ᴏ', 'p': 'ᴘ',
    'q': 'ǫ', 'r': 'ʀ', 's': 'ꜱ', 't': 'ᴛ', 'u': 'ᴜ', 'v': 'ᴠ', 'w': 'ᴡ', 'y': 'ʏ', 'z': 'ᴢ',
    # кириллица (из образца)
    'а': 'ᴀ', 'б': 'б', 'в': 'ʙ', 'г': 'ᴦ', 'д': 'д', 'е': 'ᴇ', 'ё': 'ё', 'ж': 'ж',
    'з': 'з', 'и': 'и', 'й': 'й', 'к': 'ᴋ', 'л': 'ᴧ', 'м': 'ʍ', 'н': 'н', 'о': 'о',
    'п': 'ᴨ', 'р': 'ᴩ', 'с': 'ᴄ', 'т': 'ᴛ', 'у': 'у', 'ф': 'ɸ', 'х': 'х', 'ц': 'ц',
    'ч': 'ч', 'ш': 'ɯ', 'щ': 'щ', 'ъ': 'ъ', 'ы': 'ы', 'ь': 'ь', 'э': '϶', 'ю': 'ю', 'я': 'я',
}

def to_font(text: str) -> str:
    # Символы без замены (цифры, знаки) остаются как есть
    return ''.join(FONT.get(ch.lower(), ch) for ch in text)[:32]  # Discord: макс. 32 символа

intents = discord.Intents.default()
intents.members = True          # нужно для ников и on_member_join
intents.message_content = True  # нужно для команд с префиксом

bot = commands.Bot(command_prefix='!', intents=intents)

async def apply_font(member: discord.Member) -> bool:
    new_name = to_font(member.display_name)
    if new_name == member.display_name:
        return False
    try:
        await member.edit(nick=new_name, reason="Смена шрифта ника")
        return True
    except discord.Forbidden:
        # Владельца сервера и пользователей выше бота в иерархии ролей бот не может переименовать
        return False

@bot.event
async def on_ready():
    print(f"Бот запущен как {bot.user}")

@bot.event
async def on_member_join(member: discord.Member):
    await apply_font(member)

@bot.command(name='smallcaps')
@commands.has_permissions(manage_nicknames=True)
async def smallcaps_all(ctx: commands.Context):
    """Меняет шрифт у всех участников сервера."""
    msg = await ctx.send("Начинаю смену ников...")
    changed = 0
    for member in ctx.guild.members:
        if member.bot:
            continue
        if await apply_font(member):
            changed += 1
        await asyncio.sleep(1.5)  # защита от рейт-лимитов Discord
    await msg.edit(content=f"Готово. Изменено ников: {changed}")

@bot.command(name='fontme')
async def font_me(ctx: commands.Context):
    """Меняет шрифт только у того, кто вызвал команду."""
    if await apply_font(ctx.author):
        await ctx.send("Ник обновлён.")
    else:
        await ctx.send("Не удалось сменить ник (возможно, у вас выше роль, чем у бота).")

@bot.command(name='font')
async def font_preview(ctx: commands.Context, *, text: str):
    """Показывает текст в новом шрифте без смены ника."""
    await ctx.send(to_font(text))

bot.run(TOKEN)
