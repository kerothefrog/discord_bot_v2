import json, discord
from core.classes import Cog_Extension
from discord.ext import commands

class Text_Interaction(Cog_Extension):

    @commands.command(help="test")
    async def test(self, ctx:commands.Context):
        await ctx.send('long time no see guys')



async def setup(bot:commands.Bot):
    await bot.add_cog(Text_Interaction(bot))