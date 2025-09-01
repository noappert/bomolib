import discord
from db.setup import Money, MoneyTranfer, Banks
from uuid import uuid4
import re

print("Chargement de la commande money...")


def split_every_4_digits(number):
    s = str(number)[::-1]
    groups = re.findall(".{1,4}", s)
    return "-".join(group[::-1] for group in groups)[::-1]


def setup(bot):
    """
    Commande de gestion d'argent par l'utilisateur.
    """

    @bot.slash_command(description="Affiche le ping du bot")
    async def money(
        ctx,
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

        if membre is None:
            membre = ctx.author

        serverID = ctx.guild.id

        bank_selector = Banks.selectBy(server=serverID, userId=membre.id)
        if bank_selector.count() == 0:
            accountID = (
                f"DC-{split_every_4_digits(str(uuid4().int % (10 ** 16)).zfill(16))}"
            )
            while Banks.selectBy(accountNum=accountID).count() > 0:
                accountID = f"DC-{split_every_4_digits(str(uuid4().int % (10 ** 16)).zfill(16))}"
            while Money.selectBy(accountNum=accountID).count() > 0:
                bank = Banks.selectBy(accountNum=accountID).getOne(None)
                if bank:
                    bank.destroySelf()

            Banks(
                server=serverID,
                userId=membre.id,
                accountNum=accountID,
            )
            Money(
                money=0,
                type="💰",
                accountNum=accountID,
            )

        bank = bank_selector[0]
        money = Money.selectBy(accountNum=bank.accountNum).getOne(None)
        embed = discord.Embed(
            title=f"Compte Bancaire de {membre.display_name}",
            color=discord.Color.gold(),
        )
        embed.add_field(name="Compte", value=f"`{bank.accountNum}`", inline=False)
        embed.add_field(
            name="Solde", value=f"**`{money.money}{money.type}`**", inline=False
        )
        embed.set_thumbnail(url=membre.display_avatar.url)

        await ctx.respond(embed=embed, ephemeral=True)
