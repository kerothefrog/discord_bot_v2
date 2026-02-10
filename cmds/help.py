import discord
from core.classes import Cog_Extension
from discord.ext import commands
from get_time import get_time

class Help(Cog_Extension):

    @commands.command(help="the page you are looking at right now")
    async def help(self, ctx:commands.Context):
        try:
            view = HelpPageCategoryView(cogs=self.bot.cogs)
            await ctx.reply(view=view)
        except Exception as e:
            await ctx.reply("something has gone wrong")
            print(f"[{get_time()}] helppage:helppage:{e}")
###
# custom classes
###

class HelpPageCategoryView(discord.ui.View):
    def __init__(self,cogs:dict[str,commands.Cog], timeout = 300):
        super().__init__(timeout=timeout)
        self.cogs = cogs


        self.overviewEmbed = discord.Embed()
        for category in self.get_categories():
            self.overviewEmbed.add_field(name=category, value="", inline=False)


        self.categorySelect.options = [discord.SelectOption(label="Overview")]
        self.categorySelect.options.extend([discord.SelectOption(label=i) for i in self.get_categories()])

# line 24: (from claude)
# When you use @discord.ui.select(), the decorator doesn't just mark a method—it transforms the method into a discord.ui.Select object.
# So self.categorySelect is actually a Select component instance, not a method.
# Here's what happens:
# At class definition: The decorator wraps your async function and creates a discord.ui.Select object
# At instantiation: When you create an instance, that Select object becomes an attribute with properties like options, disabled, placeholder, etc.
# The callback is stored inside: The async function you defined becomes the internal callback that fires when the select menu is interacted with

    def get_categories(self):
        lst = []
        for category in self.cogs:
            lst.append(category)
        return lst


    @discord.ui.select(
        placeholder="Choose a category",
        min_values=1,
        max_values=1
    )
    async def categorySelect(self, interaction:discord.Interaction, select:discord.ui.Select):
        if select.values[0] == "Overview":
            await interaction.response.edit_message(view=self, embed=self.overviewEmbed)
        else:
            embed = discord.Embed()
            for cmd in self.cogs.get(select.values[0]).get_commands():
                embed.add_field(name="?"+cmd.name, value=cmd.help, inline=False)
            await interaction.response.edit_message(view=self, embed=embed)
        


async def setup(bot:commands.Bot):
    await bot.add_cog(Help(bot=bot))