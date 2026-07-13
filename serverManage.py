from datetime import timedelta

import discord


class ServerManager:
    def is_guild_admin(self, message: discord.Message) -> bool:
        if message.guild is None or not isinstance(message.author, discord.Member):
            return False
        permissions = message.author.guild_permissions
        return (
            permissions.administrator
            or permissions.manage_guild
            or permissions.kick_members
            or permissions.ban_members
        )

    def parse_duration(self, value: str) -> int | None:
        try:
            if value.endswith("m"):
                return int(value[:-1]) * 60
            if value.endswith("h"):
                return int(value[:-1]) * 60 * 60
            if value.endswith("d"):
                return int(value[:-1]) * 60 * 60 * 24
            return int(value) * 60
        except ValueError:
            return None

    def format_permissions_help(self) -> str:
        return (
            "Moderation commands:\n"
            "`/modhelp` - show moderation commands\n"
            "`/timeout @user 10m [reason]` - place a user in timeout\n"
            "`/kick @user [reason]` - kick a user from the server\n"
            "`/ban @user [reason]` - ban a user from the server\n"
            "`/create_channel text|voice name` - create a text or voice channel"
        )

    async def handle_message(self, message: discord.Message) -> bool:
        if message.content.startswith("/modhelp"):
            await message.channel.send(self.format_permissions_help())
            return True

        if not self.is_guild_admin(message):
            return False

        if message.content.startswith("/timeout"):
            parts = message.content.strip().split()
            if not parts or len(parts) < 2:
                await message.channel.send("Usage: `/timeout @user 10m [reason]`")
                return True

            target = message.mentions[0] if message.mentions else None
            if target is None:
                await message.channel.send("Usage: `/timeout @user 10m [reason]`")
                return True

            duration_arg = parts[2] if len(parts) > 2 else ""
            duration = self.parse_duration(duration_arg)
            if duration is None or duration <= 0:
                await message.channel.send(
                    "Please provide a valid duration like `10m`, `1h`, or `1d`."
                )
                return True

            reason = " ".join(parts[3:]) if len(parts) > 3 else "No reason provided"
            until = discord.utils.utcnow() + timedelta(seconds=duration)
            await target.timeout(until=until, reason=reason)
            await message.channel.send(
                f"⏳ {target.mention} has been timed out for {duration_arg}."
            )
            return True

        if message.content.startswith("/kick"):
            target = message.mentions[0] if message.mentions else None
            if target is None:
                await message.channel.send("Usage: `/kick @user [reason]`")
                return True

            parts = message.content.strip().split()
            reason = " ".join(parts[2:]) if len(parts) > 2 else "No reason provided"
            await target.kick(reason=reason)
            await message.channel.send(
                f"👢 {target.mention} was kicked from the server."
            )
            return True

        if message.content.startswith("/ban"):
            target = message.mentions[0] if message.mentions else None
            if target is None:
                await message.channel.send("Usage: `/ban @user [reason]`")
                return True

            parts = message.content.strip().split()
            reason = " ".join(parts[2:]) if len(parts) > 2 else "No reason provided"
            await message.guild.ban(target, reason=reason, delete_message_days=0)
            await message.channel.send(
                f"🔨 {target.mention} was banned from the server."
            )
            return True

        if message.content.startswith("/create_channel"):
            parts = message.content.strip().split()
            if len(parts) < 3:
                await message.channel.send(
                    "Usage: `/create_channel text|voice channel-name`"
                )
                return True

            channel_type = parts[1].lower()
            channel_name = "-".join(parts[2:])
            if channel_type == "text":
                await message.guild.create_text_channel(channel_name)
                await message.channel.send(f"✅ Created text channel `{channel_name}`.")
            elif channel_type == "voice":
                await message.guild.create_voice_channel(channel_name)
                await message.channel.send(
                    f"✅ Created voice channel `{channel_name}`."
                )
            else:
                await message.channel.send("Channel type must be `text` or `voice`.")
            return True

        return False
