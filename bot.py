import discord, json, asyncio, os
from discord.ext import commands
from get_time import get_time

try:
    with open("token/token_local.json") as f:
        token = json.load(f)
except FileNotFoundError:
    with open("token/token.json") as f:
        token = json.load(f)

intents = discord.Intents.all()
bot = commands.Bot(command_prefix='?',intents=intents, help_command=None)

@bot.event
async def on_ready():
    print(">> The Bot is online")

@bot.command(help="load a extension, use 'file name'")
async def load(ctx:commands.Context, extension):
    try:
        await bot.load_extension(f"cmds.{extension}")
        await ctx.reply(f"Load {extension} done.")
    
    except commands.ExtensionNotFound:
        await ctx.reply(f'{extension} not found.')
    except commands.ExtensionAlreadyLoaded:
        await ctx.reply(f'{extension} is already loaded.')
    except commands.ExtensionFailed as e:
        await ctx.reply(f'failed to load {extension}, {e.original}.')
    except Exception as e:
        await ctx.reply(f"something has gone wrong.")
        print(f"[{get_time()}] bot:load:{e}")

@bot.command(help="unload a extension, use 'file name'")
async def unload(ctx:commands.Context, extension):
    try:
        await bot.unload_extension(f"cmds.{extension}")
        await ctx.reply(f"Unload {extension} done.")

    except commands.ExtensionNotLoaded:
        await ctx.reply(f'{extension} is not currently loaded.')
    except commands.ExtensionNotFound:
        await ctx.reply(f'{extension} not found')
    except Exception as e:
        await ctx.reply(f"something has gone wrong.")
        print(f"[{get_time()}] bot:unload:{e}")

@bot.command(help="reload a extension, use 'file name'")
async def reload(ctx:commands.Context, extension):
    try:
        await bot.reload_extension(f"cmds.{extension}")
        await ctx.reply(f"Reload {extension} done.")

    except commands.ExtensionNotFound:
        await ctx.reply(f'{extension} not found.')
    except commands.ExtensionNotLoaded:
        await ctx.reply(f'{extension} is not currently loaded.')
    except commands.ExtensionFailed as e:
        await ctx.reply(f'failed to reload {extension}, {e.original}.')
    except Exception as e:
        await ctx.reply(f"something has gone wrong.")
        print(f"[{get_time()}] bot:reload:{e}")



async def main():
    for filename in os.listdir("./cmds"):
        if filename.endswith(".py"):
            await bot.load_extension(f"cmds.{filename[:-3]}")
    await bot.start(token["TOKEN"])

if __name__ == "__main__":
    asyncio.run(main())