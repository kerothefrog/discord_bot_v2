import discord
from core.classes import Cog_Extension
from discord.ext import commands
import yt_dlp
from yt_dlp import YoutubeDL
from get_time import get_time

class Song:
    def __init__(self, title, source):
        self.title:str = title
        self.source:str = source

class Server_Voice:
    def __init__(self):
        self.voice_client:discord.VoiceClient = None
        self.music_queue:list[Song] = []

class MyLogger(object):
    def debug(self, msg):
        pass

    def warning(self, msg):
        pass

    def error(self, msg):
        pass

YDL_OPTS = {
    "format":"bestaudio",
    "default_search":"error",
    "quiet":True,
    "no_warnings":True,
    "logger":MyLogger(),
    "noplaylist":True
}

#can someone please explain how ts work cause idfk
FFMPEG_OPTIONS = {
    'before_options': '-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5', 
    'options': '-vn'
}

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
            print(f"[{get_time()}] music:join:{e}")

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
            print(f"[{get_time()}] music:leave:{e}")

    @commands.command(help="show the music queue")
    async def queue(self, ctx:commands.Context):
        try:
            if self.server_voices.get(ctx.guild.id) == None:
                self.init_voice_client(guild_id=ctx.guild.id)

            lst = []
            # await ctx.reply(self.server_voices.get(ctx.guild.id).music_queue)
            for songObj in self.server_voices.get(ctx.guild.id).music_queue:
                lst.append(songObj.title)

            await ctx.reply(lst)
        except Exception as e:
            await ctx.reply("something has gone wrong")
            print(f"[{get_time()}] music:queue:{e}")

    # only adds song in to queue, still need to type ?play to play
    @commands.command(help="adds songs into queue, ?add [link]")
    async def add(self, ctx:commands.Context, link:str):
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

            with YoutubeDL(YDL_OPTS) as ydl:
                info = ydl.extract_info(url=link, download=False)

            title = info.get('title')

            self.server_voices.get(ctx.guild.id).music_queue.append(Song(title=title, source=link))

            await ctx.reply(f"added song {title} into queue")
        except yt_dlp.utils.DownloadError:
            await ctx.reply("download error, make sure the given url is valid or it's just that I don't support that platform")
        except Exception as e:
            await ctx.reply("something has gone wrong")
            print(f"[{get_time()}] music:add:{e}")

    @commands.command(help="pause the music")
    async def pause(self, ctx:commands.Context):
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
            
            if self.server_voices.get(ctx.guild.id).voice_client.is_paused():
                await ctx.reply("it's already paused")
                return
            elif self.server_voices.get(ctx.guild.id).voice_client.is_playing():
                self.server_voices.get(ctx.guild.id).voice_client.pause()
                await ctx.reply("paused")
                return
            else:
                await ctx.reply("no audio playing")
                return
        except Exception as e:
            await ctx.reply("something has gone wrong")
            print(f"[{get_time()}] music:pause:{e}")

    @commands.command(help="resume the music")
    async def resume(self, ctx:commands.Context):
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
            
            if self.server_voices.get(ctx.guild.id).voice_client.is_paused():
                self.server_voices.get(ctx.guild.id).voice_client.resume()
                await ctx.reply("resumed")
                return
            elif self.server_voices.get(ctx.guild.id).voice_client.is_playing():
                await ctx.reply("an audio is being played")
            else:
                await ctx.reply("no audio playing")
        except Exception as e:
            await ctx.reply("something has gone wrong")
            print(f"[{get_time()}] music:resume:{e}")

    @commands.command(help="stop the music and clear the music queue")
    async def stop(self, ctx:commands.Context):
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

            self.server_voices.get(ctx.guild.id).music_queue.clear()
            if not self.server_voices.get(ctx.guild.id).voice_client.is_playing():
                await ctx.reply("no audio playing, queue emptied")
                return
            else:
                self.server_voices.get(ctx.guild.id).voice_client.stop()
                await ctx.reply("stopped, queue emptied")
                return
        except Exception as e:
            await ctx.reply("something has gone wrong")
            print(f"[{get_time()}] music:stop:{e}")

    @commands.command(help="skip the current playing song")
    async def skip(self, ctx:commands.Context):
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
        
        if self.server_voices.get(ctx.guild.id).voice_client.is_playing() or self.server_voices.get(ctx.guild.id).voice_client.is_paused():
            self.server_voices.get(ctx.guild.id).voice_client.stop()
            await ctx.reply("skipped")
            return
        else:
            if len(self.server_voices.get(ctx.guild.id).music_queue) > 0:
                self.server_voices.get(ctx.guild.id).music_queue.pop(0)
                await ctx.reply("skipped")
                return
            else:
                await ctx.reply("there are no songs in the queue")
                return

    @commands.command(help="start to play the songs in the music queue")
    async def play(self, ctx:commands.Context):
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
            
            if self.server_voices.get(ctx.guild.id).voice_client.is_playing():
                await ctx.reply("the bot is already playing music")
                return
            
            if self.server_voices.get(ctx.guild.id).voice_client.is_paused():
                await ctx.reply("the music is paused")
                return
            
            if self.server_voices.get(ctx.guild.id).music_queue == []:
                await ctx.reply("the music queue is empty")
                return

            source = self.server_voices.get(ctx.guild.id).music_queue.pop(0).source
            with YoutubeDL(YDL_OPTS) as ydl:
                info = ydl.extract_info(url=source, download=False)


            self.server_voices.get(ctx.guild.id).voice_client.play(source=discord.FFmpegPCMAudio(source=info.get('url'), **FFMPEG_OPTIONS), after=lambda e: self.play_next(guild_id=ctx.guild.id))
        except Exception as e:
            await ctx.reply("something has gone wrong")
            print(f"[{get_time()}] music:play:{e}")
        
    def play_next(self, guild_id:int):
        try:
            if len(self.server_voices.get(guild_id).music_queue) == 0:
                # print(f"[{get_time()}] queue empty rahh")
                return

            source = self.server_voices.get(guild_id).music_queue.pop(0).source
            with YoutubeDL(YDL_OPTS) as ydl:
                info = ydl.extract_info(url=source, download=False)

            self.server_voices.get(guild_id).voice_client.play(source=discord.FFmpegPCMAudio(source=info.get('url'), **FFMPEG_OPTIONS), after=lambda e: self.play_next(guild_id=guild_id))
        except Exception as e:
            print(f"[{get_time()}] music:play_next:{e}")

async def setup(bot:commands.Bot):
    await bot.add_cog(Music(bot))