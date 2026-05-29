from flask import Flask
from threading import Thread
import discord
from discord.ext import commands

TOKEN = "MTUwOTc1NTk2MTgwNjU1MzIwMA.GM--pR.EAy7VGmyQPr-FBCo3MsIPXXmdWXwvMJG2FII5Y"

app = Flask('')

@app.route('/')
def home():
    return "BOT ONLINE"

def run():
    app.run(host='0.0.0.0', port=8080)

def keep_alive():
    t = Thread(target=run)
    t.start()

intents = discord.Intents.all()

bot = commands.Bot(
    command_prefix="!",
    intents=intents
)

banned_words = [
    "fdp",
    "puta",
    "vsf",
    "caralho"
]

@bot.event
async def on_ready():
    print(f'✅ {bot.user} online')

@bot.event
async def on_message(message):

    if message.author.bot:
        return

    msg = message.content.lower()

    for word in banned_words:

        if word in msg:

            await message.delete()

            warn = await message.channel.send(
                f'⚠️ {message.author.mention} mensagem apagada.'
            )

            await warn.delete(delay=3)

    await bot.process_commands(message)

@bot.command()
async def ping(ctx):

    await ctx.send("🏓 Pong!")

@bot.command()
async def vendas(ctx):

    embed = discord.Embed(
        title="🛒 JP STORE",
        description="""
💎 100 Robux — R$3,60
💎 400 Robux — R$10
💎 800 Robux — R$19
        """,
        color=0x9333ea
    )

    await ctx.send(embed=embed)

@bot.command()
async def clear(ctx, amount: int):

    await ctx.channel.purge(limit=amount)

    msg = await ctx.send(
        f'✅ {amount} mensagens apagadas.'
    )

    await msg.delete(delay=3)

@bot.command()
async def ticket(ctx):

    overwrites = {

        ctx.guild.default_role:
        discord.PermissionOverwrite(
            view_channel=False
        ),

        ctx.author:
        discord.PermissionOverwrite(
            view_channel=True,
            send_messages=True
        )

    }

    channel = await ctx.guild.create_text_channel(

        name=f"ticket-{ctx.author.name}",
        overwrites=overwrites

    )

    await channel.send(
        f'🎫 Ticket criado {ctx.author.mention}'
    )

keep_alive()

bot.run(TOKEN)