import discord
from db.setup import Money, MoneyTranfer, Banks

print("Chargement de la commande moneyadd...")

def setup(bot):
    """
    Commande de gestion d'argent par l'utilisateur.
    """

    @bot.slash_command(description="Modifier l'argent d'un membre")
    async def addmoney(
        ctx,
        membre: discord.Option(
            discord.Member,
            required=True,
            description="Le membre dont éditer l'argent",
        ),  # type: ignore
        montant: discord.Option(
            int,
            required=True,
            description="Le nouveau montant d'argent",
        ),  # type: ignore
    ):
        if not ctx.author.guild_permissions.administrator:
            await ctx.respond(
                "Vous devez être administrateur pour utiliser cette commande.",
                ephemeral=True,
            )
            return

        serverID = ctx.guild.id
        bank_selector = Banks.selectBy(server=serverID, userId=membre.id)
        if bank_selector.count() == 0:
            await ctx.respond("Ce membre n'a pas de compte bancaire.", ephemeral=True)
            return

        bank = bank_selector[0]
        money = Money.selectBy(accountNum=bank.accountNum).getOne(None)
        if not money:
            await ctx.respond("Aucun solde trouvé pour ce compte.", ephemeral=True)
            return

        money.money += montant  # Met à jour le montant

        embed = discord.Embed(
            title="Solde modifié",
            description=f"Le solde de {membre.mention} est maintenant de `{money.money}{money.type}`.",
            color=discord.Color.green(),
        )
        embed.add_field(name="Compte", value=f"`{bank.accountNum}`", inline=False)
        await ctx.respond(embed=embed, ephemeral=True)
