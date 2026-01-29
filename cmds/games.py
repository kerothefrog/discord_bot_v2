import json, discord, random
from core.classes import Cog_Extension
from discord.ext import commands

with open('setting.json',mode='r',encoding='utf8') as jfile:#'r' means read
    jdata = json.load(jfile)

class Games(Cog_Extension):
    def __init__(self, bot):
        self.bot = bot

        #{server_id(int):[currgame(str), game(class), gamechannel(discord.TextChannel)] , ...}
        self.data = {}

        self.guess_the_number = Guess_The_Number()
        self.options = {"guess the number":self.guess_the_number}

    def init_data(self, guild_id:int):
        self.data[guild_id] = [None, None, None]


    @commands.command(help="games avaliable")
    async def avaliable_games(self, ctx:commands.Context):
        try:
            # output = ""
            # for opt in self.options:
            #     output += opt
            #     output += "\n"

            # await ctx.reply(output)
            embed=discord.Embed(title="Avaliable games", color=0x7ae4ff)
            temp = 1

            for opt in self.options:
                embed.add_field(name=str(temp), value=opt, inline=True)
                temp += 1
            
            await ctx.reply(embed=embed)
        except Exception as e:
            await ctx.reply("something has gone wrong")
            print(f"games:avaliable_games:{e}")

    @commands.command(help="play game from avaliable games")
    async def play_game(self, ctx:commands.Context, *name):
        try:
            # if self.curr_game != None:
            #     if ctx.channel == self.game_channel:
            #         await ctx.reply("There's already a game going on")
            #     else:
            #         await ctx.reply(f"A game is taking place at {self.game_channel.name}")
            #     return 
            
            if self.data.get(ctx.guild.id) == None:
                self.init_data(guild_id=ctx.guild.id)

            if self.data.get(ctx.guild.id)[0] != None:
                if ctx.channel == self.data.get(ctx.guild.id)[2]:
                    await ctx.reply("There's already a game going on")
                else:
                    await ctx.reply(f"A game is taking place at {self.data.get(ctx.guild.id)[2].name}")
                return

            name = list(name)
            option = ""
            for i in range(len(name)):
                option += name[i]
                option += " "
            option = option[:-1]

            if self.options.get(option) == None:
                await ctx.reply("This game doesn't seem to be in the avaliable game list gng")
                return
            
            # self.curr_game = option
            # self.game = self.options[option]
            # self.game.__init__()
            # self.game_channel = ctx.channel
            self.data.get(ctx.guild.id)[0] = option
            self.data.get(ctx.guild.id)[1] = self.options[option]
            self.data.get(ctx.guild.id)[1].__init__()
            self.data.get(ctx.guild.id)[2] = ctx.channel

            await self.game_starting_words(ctx=ctx)
        except Exception as e:
            await ctx.reply("something has gone wrong")
            print(f"games:play_game:{e}")

    async def game_starting_words(self,ctx:commands.Context):
        try:
            if self.data.get(ctx.guild.id)[0] == "guess the number":
                txt = "Every one can participate\nsend a integer in this channel to start guessing"

            await ctx.reply(txt)
        except Exception as e:
            await ctx.reply("something has gone wrong")
            print(f"games:game_starting_words:{e}")

    @commands.command(help="quit the game")
    async def quit_game(self, ctx:commands.Context):
        try:
            if self.data.get(ctx.guild.id) == None:
                self.init_data(guild_id=ctx.guild.id)

            if self.data.get(ctx.guild.id)[0] == None:
                await ctx.reply("There isn't actually any game going on right now")
                return

            if self.data.get(ctx.guild.id)[2] != ctx.channel:
                await ctx.reply(f"Go to channel:{self.data.get(ctx.guild.id)[2].name} and use this command there")
                return

            self.data.get(ctx.guild.id)[0] = None
            self.data.get(ctx.guild.id)[1] = None
            self.data.get(ctx.guild.id)[2] = None
            await ctx.reply("Successfully quit the game")
        except Exception as e:
            await ctx.reply("something has gone wrong")
            print(f"games:quit_game:{e}")

    @commands.command(help="show current game status")
    async def curr_game_status(self, ctx:commands.Context):
        try:
            if self.data.get(ctx.guild.id) == None:
                self.init_data(guild_id=ctx.guild.id)

            # await ctx.reply(f"current game: {self.data.get(ctx.guild.id)[0]}, channel: {self.data.get(ctx.guild.id)[2]}")
            embed=discord.Embed(title="Current Game Status", color=0x7ae4ff)
            embed.add_field(name="current game", value=self.data.get(ctx.guild.id)[0], inline=True)
            embed.add_field(name="channel", value=self.data.get(ctx.guild.id)[2], inline=True)
            await ctx.reply(embed=embed)
        except Exception as e:
            await ctx.reply("something has gone wrong")
            print(f"games:curr_game_status:{e}")

    @commands.Cog.listener()
    async def on_message(self, msg:discord.Message):
        if self.data.get(msg.guild.id) == None:
            self.init_data(guild_id=msg.guild.id)

        if msg.channel != self.data.get(msg.guild.id)[2]:
            return

        if msg.author.bot:
            return 
        
        if self.data.get(msg.guild.id)[0] == None:
            return
        elif self.data.get(msg.guild.id)[0] == "guess the number":
            try:
                num = int(msg.content)
                txt = self.data.get(msg.guild.id)[1].attempt(num=num)
                await msg.channel.send(txt)
                if txt == "Correct!":
                    
                    self.data.get(msg.guild.id)[0] = None
                    self.data.get(msg.guild.id)[1] = None
                    self.data.get(msg.guild.id)[2] = None
            except ValueError:
                #await msg.channel.send('valueerror')
                pass
        else:
            await msg.channel.send('wtf')

class Guess_The_Number:
    def __init__(self):
        self.ceil = 1000000
        self.floor = 0
        self.target = random.randint(self.floor,self.ceil)
        self.name = "guess the number"
        self.win = False
        

    def attempt(self, num:int):
        if self.target < num < self.ceil:
            self.ceil = num
            return f"It's between {self.floor} ~ {self.ceil}"
        elif self.floor < num < self.target:
            self.floor = num
            return f"It's between {self.floor} ~ {self.ceil}"
        elif num == self.target:
            self.win = True
            return "Correct!"
        else:
            return f"Guess a number between {self.floor} ~ {self.ceil}"
        

async def setup(bot:commands.Bot):
    await bot.add_cog(Games(bot))