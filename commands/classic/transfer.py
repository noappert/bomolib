import discord
from db.setup import Money, MoneyTranfer, Banks
from uuid import uuid4
import re

print("Chargement de la commande transfer...")


def split_every_4_digits(number):
    s = str(number)[::-1]
    groups = re.findall(".{1,4}", s)
    return "-".join(group[::-1] for group in groups)[::-1]


def setup(bot):
    """
    Commande pour faire un virement.
    """

    @bot.slash_command(description="Modifier l'argent d'un membre")
    async def transfer(
        ctx,
        destinataire: discord.Option(
            discord.Member,
            required=True,
            description="Sélection du destinataire du virement",
        ),  # type: ignore
        montant: discord.Option(
            int,
            required=True,
            description="Le montant d'argent",
        ),  # type: ignore
        reason: discord.Option(
            str,
            required=False,
            description="La raison du virement",
        ),  # type: ignore
    ):
        if not ctx.author.guild_permissions.administrator:
            await ctx.respond(
                "Vous devez être administrateur pour utiliser cette commande.",
                ephemeral=True,
            )
            return

        serverID = ctx.guild.id
        bank_selectorDest = Banks.selectBy(server=serverID, userId=destinataire.id)
        bank_selectorFrom = Banks.selectBy(server=serverID, userId=ctx.author.id)

        if bank_selectorDest.count() == 0:
            await ctx.respond("Ce membre n'a pas de compte bancaire.", ephemeral=True)
            return
        if bank_selectorFrom.count() == 0:
            await ctx.respond("Vous n'avez pas de compte bancaire.", ephemeral=True)
            return

        bankDest = bank_selectorDest[0]
        bankFrom = bank_selectorFrom[0]

        moneyFrom = Money.selectBy(accountNum=bankFrom.accountNum).getOne(None)
        moneyDest = Money.selectBy(accountNum=bankDest.accountNum).getOne(None)

        if not moneyFrom:
            await ctx.respond("Aucun solde trouvé pour ce compte.", ephemeral=True)
            return
        if not moneyDest:
            await ctx.respond("Aucun solde trouvé pour ce compte.", ephemeral=True)
            return
        
        if moneyFrom.money < montant:
            await ctx.respond("Vous n'avez pas assez d'argent pour ce virement.", ephemeral=True)
            return

        moneyFrom.money -= montant
        moneyDest.money += montant
        codet = f"VM-{split_every_4_digits(str(uuid4().int % (10 ** 16)).zfill(16))}"

        MoneyTranfer(
            moneyFrom=bankFrom.accountNum,
            moneyTo=bankDest.accountNum,
            transferCode=codet,
            reason=reason if reason else "Aucune raison fournie",
        )

        transfer = MoneyTranfer.selectBy(transferCode=codet).getOne(None)
        if not transfer:
            await ctx.respond("Erreur lors de la création du virement.", ephemeral=True)
            return

        embed = discord.Embed(
            title="Virement effectué",
            description=f"Vous avez envoyé à {destinataire.mention} `{montant}{moneyDest.type}`.",
            color=discord.Color.green(),
        )
        embed.add_field(name="Votre compte", value=f"`{bankFrom.accountNum}`", inline=False)
        embed.add_field(name="Compte du bénéficiaire", value=f"`{bankDest.accountNum}`", inline=False)
        embed.add_field(name="ID du virement", value=f"`{transfer.transferCode}`", inline=False)
        if reason:
            embed.add_field(name="Raison", value=reason, inline=False)
        await ctx.respond(embed=embed, ephemeral=True)
