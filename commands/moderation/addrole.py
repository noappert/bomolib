import discord

print("Chargement de la commande addrole...")

def setup(bot):
    """
    Ajout de rôle à un membre
    """

    @bot.slash_command(description="Supprimer des messages")
    async def addrole(
        ctx,
        role: discord.Option(
            discord.Role,
            required=True,
            description="Rôle à ajouter",
        ),  # type: ignore
        membres: discord.Option(
            discord.Member,
            required=False,
            description="Séléctionner un membre",
        ),  # type: ignore
    ):
        if isinstance(ctx.channel, discord.DMChannel):
            await ctx.respond(
                "Les commandes slash ne sont pas autorisées en message privé."
            )
            return

        await ctx.defer(ephemeral=True)

        if not ctx.author.guild_permissions.administrator:
            await ctx.respond(
                "Vous devez être administrateur pour utiliser cette commande."
            )
            return
        
        if membres is None:
            membres = ctx.guild.members
        else:
            membres = [membres]

        for membre in membres:
            if role in membre.roles:
                await ctx.respond(f"{membre.mention} a déjà le rôle {role.name}.")
            else:
                await membre.add_roles(role)
                await ctx.respond(f"Le rôle {role.name} a été ajouté à {membre.mention}.")