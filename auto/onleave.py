from db.setup import Users


def setup(bot):
    @bot.event
    async def on_member_remove(member):
        verify = Users.selectBy(userId=member.id, server=member.Guild.id)
        if not member.bot:
            if verify.count() != 0:
                verify[0].isThere = str(False)
                print(f"{member.name} a été édité [isThere > False]")
        if member.name != verify[0].pseudo:
            verify[0].pseudo = member.name
            print(f"{member.name} a été édité [pseudo remis à jour]")