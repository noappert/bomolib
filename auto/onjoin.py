from db.setup import Users


def setup(bot):
    @bot.event
    async def on_member_join(member):
        verify = Users.selectBy(userId=member.id, server=member.Guild.id)
        if not member.bot:
            if verify.count() == 0:
                Users(
                    server=member.Guild.id,
                    arrivedAt=member.joined_at.strftime("%d-%m-%Y %H:%M:%S"),
                    pseudo=member.name,
                    userId=member.id,
                    isMuted=str(False),
                    isThere=str(True),
                    isBanned=str(False),
                    warns=0,
                    kicks=0,
                    bans=0,
                )
                print(f"{member.name} a été enregistré")
            else:
                verify[0].isThere = str(True)
                print(f"{member.name} a été édité [isThere > True]")
        if member.name != verify[0].pseudo:
            verify[0].pseudo = member.name
            print(f"{member.name} a été édité [pseudo remis à jour]")