import discord
from core.classes import Cog_Extension
from discord.ext import commands
from yt_dlp import YoutubeDL

class Server_Voice:
    def __init__(self):
        self.voice_client:discord.VoiceClient = None

class Music(Cog_Extension):
    def __init__(self, bot):
        self.bot = bot
        self.server_voices:dict[int,Server_Voice] = {}

    def init_voice_client(self, guild_id:int):
        self.server_voices[guild_id] = Server_Voice()

    # given a context, check if the bot has connected to the context.guild's any vc
    # can return None ofc
    def is_connected(self, ctx:commands.Context) -> discord.VoiceClient:
        voice_client = discord.utils.get(ctx.bot.voice_clients, guild=ctx.guild)
        return voice_client

    @commands.command(help="joins the vc you are in")
    async def join(self, ctx:commands.Context):
        try:
            if self.server_voices.get(ctx.guild.id) == None:
                self.init_voice_client(guild_id=ctx.guild.id)

            if self.is_connected(ctx=ctx):
                await ctx.reply("the bot is already in a vc")
                return

            if ctx.author.voice == None:
                await ctx.reply("you are not in a vc")
                return

            
            self.server_voices.get(ctx.guild.id).voice_client = await ctx.author.voice.channel.connect()
        except Exception as e:
            await ctx.reply("something has gone wrong")
            print(f"music:join:{e}")

    @commands.command(help="leaves the vc")
    async def leave(self, ctx:commands.Context):
        try:
            if self.server_voices.get(ctx.guild.id) == None:
                self.init_voice_client(guild_id=ctx.guild.id)

            if self.is_connected(ctx=ctx) == None:
                await ctx.reply("the bot isn't in a vc")
                return

            if ctx.author.voice == None:
                await ctx.reply("you are not in a vc")
                return

            if ctx.author.voice.channel != self.server_voices.get(ctx.guild.id).voice_client.channel:
                await ctx.reply("you are not in the same vc as the bot")
                return

            await self.server_voices.get(ctx.guild.id).voice_client.disconnect()
            self.server_voices.get(ctx.guild.id).__init__()
        except Exception as e:
            await ctx.reply("something has gone wrong")
            print(f"music:leave:{e}")

    @commands.command()
    async def play_test(self, ctx:commands.Context):
        try:
            yturl = "https://www.youtube.com/watch?v=OwL0sXnrGLQ"
            ydl_opts = {
                "format":"bestaudio",
                "quiet":True,
                "no_warnings":True,
                "noplaylist":True
            }
            with YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url=yturl, download=False)

            self.server_voices.get(ctx.guild.id).voice_client.play(discord.FFmpegPCMAudio(source=info.get("url")))
        except Exception as e:
            await ctx.reply("something has gone wrong")
            print(f"music:play_test:{e}")


    @commands.command()
    async def check_vc(self, ctx:commands.Context):
        print(self.is_connected(ctx=ctx))

async def setup(bot:commands.Bot):
    await bot.add_cog(Music(bot))