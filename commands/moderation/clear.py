import discord

print("Chargement de la commande clear...")

def setup(bot):
    """
    Gestion de suppression de messages.
    """

    @bot.slash_command(description="Supprimer des messages")
    async def clear(
        ctx,
        nombre: discord.Option(
            int,
            required=True,
            description="le nombre de messages à supprimer à partir du dernier (max 100)",
        ),  # type: ignore
        membre: discord.Option(
            discord.Member,
            required=False,
            description="Afficher les informations financières d'un membre si administrateur",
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
        
        
        if i := nombre:
            if i > 100:
                await ctx.respond("Le nombre de messages à supprimer ne peut pas dépasser 100.")
                return
            if membre is None:
                deleted = await ctx.channel.purge(limit=i + 1)
                await ctx.respond(f"**{len(deleted) - 1}** messages supprimés.")
            else:
                deleted = await ctx.channel.purge(limit=i + 1, check=lambda m: m.author == membre)
                await ctx.respond(f"**{len(deleted)}** messages de {membre.mention} supprimés.")