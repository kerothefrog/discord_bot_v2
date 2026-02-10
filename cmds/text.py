import json, discord
from core.classes import Cog_Extension
from discord.ext import commands
from get_time import get_time

class Text_Interaction(Cog_Extension):

    @commands.command(help="bleh")
    async def test(self, ctx:commands.Context):
        str = ""

        for k in self.bot.cogs:
            # str += f"{k}: {[cmd.name for cmd in self.bot.cogs.get(k).get_commands()]}\n"
            str += f"{k}("
            for cmd in self.bot.cogs.get(k).get_commands():
                str += f"{cmd.name}:{cmd.help}, "
            str += f")\n"

        await ctx.reply(str)



async def setup(bot:commands.Bot):
    await bot.add_cog(Text_Interaction(bot))