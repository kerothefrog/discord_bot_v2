import json, discord, random, copy
from core.classes import Cog_Extension
from discord.ext import commands
from get_time import get_time

# every game class should have a parameter called "win"


class Server_Game_Data:
    def __init__(self):
        self.currgame:str = None
        self.game = None
        self.gameChannel:discord.TextChannel = None

class Games(Cog_Extension):
    def __init__(self, bot):
        self.bot = bot

        self.data:dict[int,Server_Game_Data] = {}

        self.options = {
            "guess the number":Guess_The_Number(),
            "3a2b" : Number_Wordle()
        }

    def init_data(self, guild_id:int):
        self.data[guild_id] = Server_Game_Data()


    @commands.command(help="show games that are avaliable")
    async def available_games(self, ctx:commands.Context):
        try:
            embed=discord.Embed(title="Avaliable games", color=0x7ae4ff)
            temp = 1

            for opt in self.options:
                embed.add_field(name=str(temp), value=opt, inline=True)
                temp += 1
            
            await ctx.reply(embed=embed)
        except Exception as e:
            await ctx.reply("something has gone wrong")
            print(f"[{get_time()}] games:avaliable_games:{e}")

    @commands.command(help="play game from avaliable games, ?play_game [game name]")
    async def play_game(self, ctx:commands.Context, *name):
        try:
            if self.data.get(ctx.guild.id) == None:
                self.init_data(guild_id=ctx.guild.id)

            if self.data.get(ctx.guild.id).currgame != None:
                if ctx.channel == self.data.get(ctx.guild.id).gameChannel:
                    await ctx.reply("There's already a game going on")
                else:
                    await ctx.reply(f"A game is taking place at {self.data.get(ctx.guild.id).gameChannel.name}")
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
            
            self.data.get(ctx.guild.id).currgame = option
            self.data.get(ctx.guild.id).game = copy.deepcopy(self.options[option])
            self.data.get(ctx.guild.id).game.__init__()
            self.data.get(ctx.guild.id).gameChannel = ctx.channel

            await self.game_starting_words(ctx=ctx)
        except Exception as e:
            await ctx.reply("something has gone wrong")
            print(f"[{get_time()}] games:play_game:{e}")

    async def game_starting_words(self,ctx:commands.Context):
        try:
            if self.data.get(ctx.guild.id).currgame == "guess the number":
                txt = "Every one can participate\nsend a integer in this channel to start guessing"
            elif self.data.get(ctx.guild.id).currgame == "3a2b":
                txt = "Every on can participate\n" \
                "guess a 4 digit number based on the following hints\n" \
                "'a' means the numbers you got it right and is in the right position\n" \
                "'b' means the numbers you got it right but it's not in the right position\n" \
                "4 numbers wont repeat"

            await ctx.reply(txt)
        except Exception as e:
            await ctx.reply("something has gone wrong")
            print(f"[{get_time()}] games:game_starting_words:{e}")

    @commands.command(help="quit the game")
    async def quit_game(self, ctx:commands.Context):
        try:
            if self.data.get(ctx.guild.id) == None:
                self.init_data(guild_id=ctx.guild.id)

            if self.data.get(ctx.guild.id).currgame == None:
                await ctx.reply("There isn't actually any game going on right now")
                return

            if self.data.get(ctx.guild.id).gameChannel != ctx.channel:
                await ctx.reply(f"Go to channel:{self.data.get(ctx.guild.id).gameChannel.name} and use this command there")
                return

            self.data.get(ctx.guild.id).__init__()
            await ctx.reply("Successfully quit the game")
        except Exception as e:
            await ctx.reply("something has gone wrong")
            print(f"[{get_time()}] games:quit_game:{e}")

    @commands.command(help="show current game status")
    async def curr_game_status(self, ctx:commands.Context):
        try:
            if self.data.get(ctx.guild.id) == None:
                self.init_data(guild_id=ctx.guild.id)

            embed=discord.Embed(title="Current Game Status", color=0x7ae4ff)
            embed.add_field(name="current game", value=self.data.get(ctx.guild.id).currgame, inline=True)
            embed.add_field(name="channel", value=self.data.get(ctx.guild.id).gameChannel, inline=True)
            await ctx.reply(embed=embed)
        except Exception as e:
            await ctx.reply("something has gone wrong")
            print(f"[{get_time()}] games:curr_game_status:{e}")

    @commands.Cog.listener()
    async def on_message(self, msg:discord.Message):
        if self.data.get(msg.guild.id) == None:
            self.init_data(guild_id=msg.guild.id)

        if msg.channel != self.data.get(msg.guild.id).gameChannel:
            return

        if msg.author.bot:
            return 
        
        if self.data.get(msg.guild.id).currgame == None:
            return
        elif self.data.get(msg.guild.id).currgame == "guess the number":
            try:
                num = int(msg.content)
                txt = self.data.get(msg.guild.id).game.attempt(num=num)
                await msg.reply(txt)
                if self.data.get(msg.guild.id).game.win == True:
                    self.data.get(msg.guild.id).__init__()
            except ValueError:
                pass
        elif self.data.get(msg.guild.id).currgame == "3a2b":
            try:
                num = int(msg.content)
                await msg.reply(self.data.get(msg.guild.id).game.attempt(num=num))
                if self.data.get(msg.guild.id).game.win == True:
                    self.data.get(msg.guild.id).__init__()
            except ValueError:
                pass
        else:
            await msg.channel.send('wtf')

class Guess_The_Number:
    def __init__(self):
        # self.ceil = 1000000
        self.ceil = 10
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
        
class Number_Wordle:
    def __init__(self):
        temp = [1,2,3,4,5,6,7,8,9]
        self.target = random.sample(temp,4)
        self.win = False

    def attempt(self, num:int):
        if num < 1000 or num > 9999:
            return "guess a 4 digit number"
        
        attempt_lst = self.check_digits(num=num)
        a = 0
        b = 0
        for i in range(4):
            if attempt_lst[i] in self.target:
                if attempt_lst[i] == self.target[i]:
                    a += 1
                else:
                    b += 1
        
        if a == 4:
            self.win = True
            return "Correct!"

        return f'a:{a}, b:{b}'

    def check_digits(self, num:int):
        thousands = num // 1000
        hundreds = (num % 1000) // 100
        tens = (num % 100) // 10
        ones = num % 10

        return [thousands, hundreds, tens, ones]


async def setup(bot:commands.Bot):
    await bot.add_cog(Games(bot))