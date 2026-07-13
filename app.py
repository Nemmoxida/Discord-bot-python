import os

import discord

from umamusume.uma import UmaClient
from umamusume.umaFetch import fetch_and_save_data, load_env_file
from val import ValHandler
from serverManage import ServerManager

load_env_file()


def main() -> None:
    token = os.getenv("DISCORD_TOKEN", "").strip()
    if not token:
        raise RuntimeError("DISCORD_TOKEN is not set")

    fetch_and_save_data()

    intents = discord.Intents.default()
    intents.message_content = True
    intents.members = True

    client = UmaClient(intents=intents)
    val_handler = ValHandler()
    server_manager = ServerManager()

    @client.event
    async def on_ready() -> None:
        print(f"We have logged in as {client.user}")

    @client.event
    async def on_message(message: discord.Message) -> None:
        if message.author == client.user:
            return

        if message.guild is None:
            return

        if message.content == "/ping":
            await message.reply("Pong! 🏓 Botnya nyala nih coy!!")
            return

        if message.content.startswith("/uma") and not message.content.startswith(
            "/umastat"
        ):
            await message.channel.send(embed=client.summary_embed)
            return

        if message.content.startswith("/umastat"):
            for embed in client.leaderboard_embeds:
                await message.channel.send(embed=embed)
            return

        if message.content.startswith("/val"):
            await val_handler.handle_message(message)
            return

        if message.content.startswith(
            ("/modhelp", "/timeout", "/kick", "/ban", "/create_channel")
        ):
            await server_manager.handle_message(message)
            return

    client.run(token)


if __name__ == "__main__":
    main()
