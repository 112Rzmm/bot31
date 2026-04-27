import asyncio
import discord
from discord.ext import commands


intents = discord.Intents.all()

bot = commands.Bot(command_prefix="!", intents=intents)

ticket_counts = 0
TICKET_CHANNEL_ID = 123
TICKET_PANEL_NAME = "Panel de Support" 


@bot.event
async def on_ready():
    print("Succès : Le bot est connecté à Discord")
    asyncio.create_task(create_ticket_panel()) 


class Close(discord.ui.View):
    @discord.ui.button(label='Fermer le ticket', style=discord.ButtonStyle.red)
    async def close_ticket(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        await interaction.channel.delete(reason="Ticket closed")

class Counter(discord.ui.View):
    @discord.ui.button(label='Créer un ticket', style=discord.ButtonStyle.green)
    async def create_ticket(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        global ticket_counts
        ticket_counts += 1

        # Indiquer que l'interaction est reçue et traitée
        await interaction.response.defer(ephemeral=True)
        
        username = interaction.user.name
        channel = await interaction.guild.create_text_channel(username + "-" + str(ticket_counts))
        
        overwrite = discord.PermissionOverwrite()
        overwrite.send_messages = True
        overwrite.read_messages = True
        overwrite.view_channel = True
        
        perms = interaction.channel.overwrites_for(interaction.guild.default_role)
        perms.send_messages = False
        perms.view_channel = False
        
        await channel.set_permissions(interaction.guild.default_role, overwrite=perms)
        await channel.set_permissions(interaction.user, overwrite=overwrite)
        
        embed = discord.Embed(
            title="**Ticket de " + interaction.user.name + "**",
            description="Cliquez sur le bouton ci-dessous pour fermer le ticket.",
            color=discord.Color.green()
        )
        
        await channel.send(embed=embed, view=Close())
        await interaction.followup.send(f"Ticket créé: {channel.mention}", ephemeral=True)

async def create_ticket_panel():
    await bot.wait_until_ready()
    channel = bot.get_channel(TICKET_CHANNEL_ID)
    if channel:
        view = Counter()
        embed = discord.Embed(
            title="**" + TICKET_PANEL_NAME + "**",
            description="Cliquez sur le bouton ci-dessous pour ouvrir un ticket.",
            color=discord.Color.green()
        )
        await channel.send(view=view, embed=embed)
        print(f"Panel de ticket créé dans {channel.name}")

@bot.command(name="ticket")
@commands.has_permissions(administrator=True)
async def ticket_panel(ctx: commands.Context):
    await ctx.send("Le panel de ticket a déjà été créé et est disponible dans le canal désigné.", delete_after=10)


bot.run("")