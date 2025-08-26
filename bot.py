import os
import json
import discord
from discord import app_commands
from discord.ext import commands

SETTINGS_FILE = "guild_settings.json"

intents = discord.Intents.default()
intents.members = True
bot = commands.Bot(command_prefix="!", intents=intents)

# Load settings from file
if os.path.exists(SETTINGS_FILE):
    with open(SETTINGS_FILE, "r") as f:
        guild_settings = json.load(f)
else:
    guild_settings = {}

# Helper function to save settings
def save_settings():
    with open(SETTINGS_FILE, "w") as f:
        json.dump(guild_settings, f, indent=4)

class Welcome(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="welcome_set_channel", description="Set the welcome channel")
    async def set_channel(self, interaction: discord.Interaction):
        channels = [c for c in interaction.guild.text_channels]

        class ChannelSelect(discord.ui.Select):
            def __init__(self):
                options = [discord.SelectOption(label=c.name, value=str(c.id)) for c in channels]
                super().__init__(placeholder="Select a channel...", min_values=1, max_values=1, options=options)

            async def callback(self, select_interaction: discord.Interaction):
                channel_id = int(self.values[0])
                guild_id = str(interaction.guild.id)
                guild_settings[guild_id] = guild_settings.get(guild_id, {})
                guild_settings[guild_id]["channel_id"] = channel_id
                save_settings()
                await select_interaction.response.send_message(f"✅ Welcome channel set to <#{channel_id}>", ephemeral=True)

        view = discord.ui.View()
        view.add_item(ChannelSelect())
        await interaction.response.send_message("Select a channel for welcome messages:", view=view, ephemeral=True)

    @app_commands.command(name="welcome_enable", description="Enable welcome messages")
    async def enable(self, interaction: discord.Interaction):
        guild_id = str(interaction.guild.id)
        if guild_id in guild_settings and "channel_id" in guild_settings[guild_id]:
            guild_settings[guild_id]["enabled"] = True
            save_settings()
            await interaction.response.send_message("✅ Welcome messages enabled!", ephemeral=True)
        else:
            await interaction.response.send_message("⚠️ Set a channel first with `/welcome_set_channel`.", ephemeral=True)

    @app_commands.command(name="welcome_disable", description="Disable welcome messages")
    async def disable(self, interaction: discord.Interaction):
        guild_id = str(interaction.guild.id)
        if guild_id in guild_settings and guild_settings[guild_id].get("enabled"):
            guild_settings[guild_id]["enabled"] = False
            save_settings()
            await interaction.response.send_message("❌ Welcome messages disabled.", ephemeral=True)
        else:
            await interaction.response.send_message("⚠️ Welcome messages are not enabled.", ephemeral=True)

@bot.event
async def on_member_join(member):
    guild_id = str(member.guild.id)
    if guild_id in guild_settings:
        settings = guild_settings[guild_id]
        if settings.get("enabled") and "channel_id" in settings:
            channel = bot.get_channel(settings["channel_id"])
            if channel:
                embed = discord.Embed(
                    title=f"Welcome, {member.name}!",
                    description=f"🎉 Hey {member.mention}, welcome to **{member.guild.name}**!",
                    color=discord.Color.green()
                )
                embed.set_thumbnail(url=member.avatar.url)
                embed.set_footer(text="Enjoy your stay!")
                await channel.send(embed=embed)

@bot.event
async def on_ready():
    await bot.add_cog(Welcome(bot))
    await bot.tree.sync()
    print(f"Bot logged in as {bot.user}")

# Load the token safely
TOKEN = os.getenv("MTQwOTg3NTg4NjY1NTgwMzQxMg.GZoKHg.Fpbsr3WDqbpaFmI65FeAUoH_2FQqluw6Lrl3-s")
if not TOKEN:
    TOKEN = "MTQwOTg3NTg4NjY1NTgwMzQxMg.GZoKHg.Fpbsr3WDqbpaFmI65FeAUoH_2FQqluw6Lrl3-s"  # fallback if env variable is missing

bot.run(TOKEN)
