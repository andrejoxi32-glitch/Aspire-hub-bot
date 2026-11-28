import discord
from discord.ext import commands
import asyncio
from collections import defaultdict
import os

TOKEN = os.getenv("TOKEN")
CHANNEL_NAME = "temp-messages"
MAX_MESSAGES = 2
DELETE_AFTER = 2

intents = discord.Intents.default()
intents.message_content = True
intents.members = True
intents.guilds = True

bot = commands.Bot(command_prefix="!", intents=intents)
message_count = defaultdict(int)

@bot.event
async def on_ready():
    print(f"Bot online come {bot.user}")

    for guild in bot.guilds:
        channel = discord.utils.get(guild.text_channels, name=CHANNEL_NAME)
        if channel is None:
            overwrites = {
                guild.default_role: discord.PermissionOverwrite(send_messages=True, read_messages=True),
                guild.me: discord.PermissionOverwrite(manage_messages=True, kick_members=True, manage_channels=True)
            }
            await guild.create_text_channel(
                name=CHANNEL_NAME,
                overwrites=overwrites,
                topic="⚠️ Massimo 2 messaggi. I messaggi si eliminano dopo 2 secondi. Al terzo vieni kickato."
            )
            print(f"Canale creato in {guild.name}")

@bot.event
async def on_message(message):
    if message.author.bot:
        return

    if message.channel.name != CHANNEL_NAME:
        return

    user_id = message.author.id
    message_count[user_id] += 1

    async def delete_msg():
        await asyncio.sleep(DELETE_AFTER)
        try:
            await message.delete()
        except:
            pass

    asyncio.create_task(delete_msg())

    if message_count[user_id] > MAX_MESSAGES:
        try:
            await message.author.kick(reason="Troppi messaggi nel canale temp-messages")
            message_count[user_id] = 0
            print(f"Kickato {message.author}")
        except:
            pass

bot.run(TOKEN)
