import discord
from auto import onready
from commands import loader
from db.setup import *

set = [
    [
        "token",
        id,
        id,
        id,
        "dev",
    ],
    [
        "token",
        id,
        id,
        id,
        "main",
    ],
]

config = set[0]
v = "0.12b"

intents = discord.Intents.default()
intents.members = True

bot = discord.Bot(intents=intents)


onready.setup(bot, v, config)

loader.load_modules(bot, "commands.classic", config)
loader.load_modules(bot, "commands.maintenance", config)
loader.load_modules(bot, "commands.moderation", config)

# Lancement de discord.py
bot.run(config[0])
