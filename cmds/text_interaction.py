import json, discord
from core.classes import Cog_Extension
from discord.ext import commands

with open('setting.json',mode='r',encoding='utf8') as jfile:#'r' means read
    jdata = json.load(jfile)

class Text_Interaction(Cog_Extension):

    @commands.command(help="test")
    async def test(self, ctx:commands.Context):
        await ctx.send('long time no see guys')



async def setup(bot:commands.Bot):
    await bot.add_cog(Text_Interaction(bot))