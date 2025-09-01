import discord
from db.setup import SaveMaintenance
import json

print("Chargement de la commande maintenance...")

def setup(bot):
    """
    La commande la plus violente du bot (rien que ça)
    """
    @bot.slash_command(description="Activer/Désactiver le mode maintenance")
    async def maintenance(ctx):
        if isinstance(ctx.channel, discord.DMChannel):
            await ctx.respond(
                "Les commandes slash ne sont pas autorisées en message privé."
            )
            return
        if ctx.author.guild_permissions.administrator:
            await ctx.defer(ephemeral=True)
            if SaveMaintenance.selectBy(guildId=ctx.guild.id).count() > 0:
                save = eval(SaveMaintenance.selectBy(id=1)[0].permissions)
                role = ctx.guild.default_role
                for cat in save:
                    for salon in save[cat]:
                        for r in save[cat][salon]:
                            vc = save[cat][salon][r]["view_channel"]
                            channel = bot.get_channel(salon)
                            perms = channel.overwrites_for(role)
                            perms.view_channel=vc
                            try:
                                await channel.set_permissions(role, overwrite=perms)
                            except:
                                pass
                SaveMaintenance.selectBy(guildId=ctx.guild.id).getOne(None).destroySelf()
                await ctx.respond("**MAINTENANCE INACTIVE**\n> Commande effectuée avec succès 🎉")
            else:
                save = {}
                for salon in ctx.guild.channels:
                    if f'{salon.type}' != "category":
                        if salon.category_id == None:
                            if 'uncat' not in save:
                                save['uncat'] = {}
                        role = ctx.guild.default_role
                        if role in salon.overwrites:
                            perms = list(dir(salon.overwrites[role]))
                            j=0
                            for i in perms:
                                select = ["view_channel"]
                                if i in select:
                                    if salon.category_id == None:
                                        if salon.id not in save['uncat']:
                                            save['uncat'][salon.id] = {}
                                        if role.id not in save['uncat'][salon.id]:
                                            save['uncat'][salon.id][role.id] = {}
                                        save['uncat'][salon.id][role.id][perms[j]] = getattr(salon.overwrites[role], perms[j])
                                        setattr(salon.overwrites[role], perms[j], False)
                                    else:
                                        if salon.category_id not in save:
                                            save[salon.category_id] = {}
                                        if salon.id not in save[salon.category_id]:
                                            save[salon.category_id][salon.id] = {}
                                        if role.id not in save[salon.category_id][salon.id]:
                                            save[salon.category_id][salon.id][role.id] = {}
                                        save[salon.category_id][salon.id][role.id][perms[j]] = getattr(salon.overwrites[role], perms[j])
                                j+=1
                        perms = salon.overwrites_for(role)
                        perms.view_channel=False
                        try:
                            await salon.set_permissions(role, overwrite=perms)
                        except:
                            pass
                SaveMaintenance(
                    guildId=ctx.guild.id,
                    permissions=str(save),
                )
                await ctx.respond("**MAINTENANCE ACTIVE**\n> Commande effectuée avec succès 🎉")
        else:
            await ctx.respond("Vous n'avez pas les permissions nécessaires.", ephemeral=True)