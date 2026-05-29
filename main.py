import discord
from discord.ext import commands
from discord import app_commands
from discord.ui import View, Button, Select
from flask import Flask
from threading import Thread
import asyncio
import datetime
import os
import re
import qrcode
import json

# =========================================
# KEEP ALIVE RENDER
# =========================================

app = Flask('')

@app.route('/')
def home():
    return "JP STORE ONLINE"

def run():
    app.run(host='0.0.0.0', port=8080)

def keep_alive():
    t = Thread(target=run)
    t.start()

# =========================================
# TOKEN
# =========================================

TOKEN = os.getenv("TOKEN")

# =========================================
# BOT
# =========================================

intents = discord.Intents.all()

bot = commands.Bot(
    command_prefix="!",
    intents=intents
)

# =========================================
# CONFIG
# =========================================

CONFIG_FILE = "config.json"

default_config = {

    "staff_role": "STAFF",
    "pix_key": "8d9414bf-fc48-4158-8c1d-701a9d2716a0",
    "store_url": "https://jp-store-six.vercel.app/"

}

if not os.path.exists(CONFIG_FILE):

    with open(CONFIG_FILE, "w") as f:

        json.dump(default_config, f, indent=4)

def load_config():

    with open(CONFIG_FILE, "r") as f:

        return json.load(f)

def save_config(data):

    with open(CONFIG_FILE, "w") as f:

        json.dump(data, f, indent=4)

# =========================================
# NORMALIZAR TEXTO
# =========================================

def normalize_text(text):

    text = text.lower()

    replacements = {

        "@": "a",
        "4": "a",
        "1": "i",
        "!": "i",
        "3": "e",
        "$": "s",
        "5": "s",
        "0": "o",
        "7": "t"

    }

    for old, new in replacements.items():

        text = text.replace(old, new)

    text = re.sub(
        r'[^a-zA-Z0-9]',
        '',
        text
    )

    return text

# =========================================
# PUNIÇÃO
# =========================================

async def punish_user(message, motivo):

    try:
        await message.delete()
    except:
        pass

    timeout = datetime.timedelta(days=1)

    try:

        await message.author.timeout(
            timeout,
            reason=motivo
        )

    except:
        pass

    aviso = await message.channel.send(

        f"""
🚫 {message.author.mention} silenciado por 1 dia.

{motivo}

📜 Respeite as regras da JP STORE.
        """

    )

    await asyncio.sleep(10)

    try:
        await aviso.delete()
    except:
        pass

# =========================================
# MODERAÇÃO
# =========================================

@bot.event
async def on_message(message):

    if message.author.bot:
        return

    raw_msg = message.content.lower()

    clean_msg = normalize_text(raw_msg)

    forbidden = [

        "fdp",
        "puta",
        "viado",
        "porra",
        "caralho",
        "buceta",
        "cuzinho",
        "cu",
        "pinto",
        "penis",
        "rola",
        "sexo",
        "fuder",
        "arrombado",
        "filhodaputa",
        "vaitomarnocu",
        "lixo"

    ]

    propaganda = [

        "vendorobux",
        "robuxbarato",
        "maisbarato",
        "vendonitro",
        "vendospotify",
        "vendonetflix",
        "vendoyoutube",
        "vendoconta",
        "vendoproduto",
        "chamapv",
        "dmparacomprar",
        "discordgg",
        "http",
        "https",
        "www"

    ]

    for word in forbidden:

        if normalize_text(word) in clean_msg:

            await punish_user(

                message,
                "🚫 Linguagem ofensiva detectada."

            )

            return

    for ad in propaganda:

        if normalize_text(ad) in clean_msg:

            await punish_user(

                message,
                "📢 Divulgação detectada."

            )

            return

    await bot.process_commands(message)

# =========================================
# ONLINE
# =========================================

@bot.event
async def on_ready():

    print(f"✅ ONLINE | {bot.user}")

    await bot.change_presence(

        activity=discord.Activity(
            type=discord.ActivityType.watching,
            name="🛒 JP STORE"
        )

    )

    try:

        synced = await bot.tree.sync()

        print(f"✅ Slash sincronizados: {len(synced)}")

    except Exception as e:

        print(e)

# =========================================
# TICKETS
# =========================================

class TicketView(View):

    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(
        label="🎫 Abrir Ticket",
        style=discord.ButtonStyle.green
    )

    async def ticket(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button
    ):

        config = load_config()

        guild = interaction.guild

        existing = discord.utils.get(
            guild.channels,
            name=f"ticket-{interaction.user.name}"
        )

        if existing:

            await interaction.response.send_message(
                "❌ Você já possui ticket.",
                ephemeral=True
            )

            return

        staff_role = discord.utils.get(
            guild.roles,
            name=config["staff_role"]
        )

        overwrites = {

            guild.default_role:
            discord.PermissionOverwrite(
                view_channel=False
            ),

            interaction.user:
            discord.PermissionOverwrite(
                view_channel=True,
                send_messages=True
            ),

            staff_role:
            discord.PermissionOverwrite(
                view_channel=True,
                send_messages=True
            )

        }

        channel = await guild.create_text_channel(

            name=f"ticket-{interaction.user.name}",
            overwrites=overwrites

        )

        close = Button(
            label="🔒 Fechar Ticket",
            style=discord.ButtonStyle.red
        )

        async def close_callback(inter):

            await channel.delete()

        close.callback = close_callback

        view = View()
        view.add_item(close)

        embed = discord.Embed(

            title="🎫 Ticket Aberto",

            description="Descreva seu problema.",

            color=0x9333ea

        )

        await channel.send(

            f"{interaction.user.mention}",
            embed=embed,
            view=view

        )

        await interaction.response.send_message(

            f"✅ Ticket criado: {channel.mention}",
            ephemeral=True

        )

# =========================================
# LOJA
# =========================================

class LojaView(View):

    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(
        label="💎 Comprar Robux",
        style=discord.ButtonStyle.blurple
    )

    async def robux(

        self,
        interaction: discord.Interaction,
        button: discord.ui.Button

    ):

        embed = discord.Embed(

            title="💎 ROBUX JP STORE",

            description=(

                "💠 100 Robux = R$3,60\n"
                "💠 400 Robux = R$10,00\n\n"
                "🎟️ Sistema de cupom em breve"

            ),

            color=0x9333ea

        )

        select = Select(

            placeholder="💎 Escolha o plano",

            options=[

                discord.SelectOption(
                    label="100 Robux",
                    description="R$3,60"
                ),

                discord.SelectOption(
                    label="400 Robux",
                    description="R$10,00"
                )

            ]

        )

        async def callback(interaction2):

            plano = select.values[0]

            if "100" in plano:

                robux_unitario = 100
                preco_unitario = 3.60

            else:

                robux_unitario = 400
                preco_unitario = 10.00

            await interaction2.response.send_message(

                """
📦 Digite a quantidade desejada.

Exemplo:
1
2
5
10
50
                """,

                ephemeral=True

            )

            def check(m):

                return (
                    m.author == interaction2.user
                    and m.channel == interaction2.channel
                )

            try:

                quantidade_msg = await bot.wait_for(
                    "message",
                    timeout=60,
                    check=check
                )

            except:

                return

            try:

                quantidade = int(
                    quantidade_msg.content
                )

            except:

                await interaction2.followup.send(
                    "❌ Quantidade inválida.",
                    ephemeral=True
                )

                return

            if quantidade <= 0:

                await interaction2.followup.send(
                    "❌ Quantidade inválida.",
                    ephemeral=True
                )

                return

            total_robux = (
                robux_unitario
                * quantidade
            )

            valor_total = round(
                preco_unitario
                * quantidade,
                2
            )

            config = load_config()

            PIX_KEY = config["pix_key"]

            pix_payload = f"""
00020126580014BR.GOV.BCB.PIX0136{PIX_KEY}5204000053039865404{valor_total}5802BR5925JPSTORE6009SAOPAULO62070503***
            """

            qr = qrcode.QRCode(
                version=1,
                box_size=10,
                border=4
            )

            qr.add_data(pix_payload)

            qr.make(fit=True)

            img = qr.make_image(
                fill_color="black",
                back_color="white"
            )

            img.save("pix.png")

            file = discord.File(
                "pix.png",
                filename="pix.png"
            )

            embed = discord.Embed(

                title="🛒 PEDIDO JP STORE",

                description=(

                    f"💎 Robux Total: {total_robux}\n\n"

                    f"📦 Quantidade: {quantidade}\n\n"

                    f"💰 Valor Total: R${valor_total}\n\n"

                    f"🎟️ Sistema de cupom em breve.\n\n"

                    f"📲 Escaneie o QR Code abaixo."

                ),

                color=0x22c55e

            )

            embed.set_image(
                url="attachment://pix.png"
            )

            embed.set_footer(
                text="JP STORE • Pagamento Seguro"
            )

            await interaction2.followup.send(

                embed=embed,
                file=file,
                ephemeral=True

            )

        select.callback = callback

        view = View()
        view.add_item(select)

        await interaction.response.send_message(

            embed=embed,
            view=view,
            ephemeral=True

        )

# =========================================
# SLASH COMMANDS
# =========================================

@bot.tree.command(
    name="painel",
    description="Painel de tickets"
)

async def painel(interaction: discord.Interaction):

    embed = discord.Embed(

        title="🎫 CENTRAL DE SUPORTE",

        description="Clique abaixo para abrir ticket.",

        color=0x9333ea

    )

    await interaction.response.send_message(

        embed=embed,
        view=TicketView()

    )

@bot.tree.command(
    name="loja",
    description="Abrir loja JP STORE"
)

async def loja(interaction: discord.Interaction):

    embed = discord.Embed(

        title="🛒 JP STORE",

        description="Sistema oficial da loja.",

        color=0x9333ea

    )

    await interaction.response.send_message(

        embed=embed,
        view=LojaView()

    )

# =========================================
# CONFIG
# =========================================

@bot.tree.command(
    name="config",
    description="Configurar bot"
)

async def config(interaction: discord.Interaction):

    config = load_config()

    embed = discord.Embed(

        title="⚙️ CONFIG JP STORE",

        description=(

            f"👮 STAFF: `{config['staff_role']}`\n"
            f"💳 PIX: `{config['pix_key']}`\n"
            f"🌐 LOJA: `{config['store_url']}`"

        ),

        color=0x9333ea

    )

    await interaction.response.send_message(
        embed=embed,
        ephemeral=True
    )

# =========================================
# START
# =========================================

keep_alive()

bot.run(TOKEN)