import os

import discord

from umamusume.uma import UmaClient
from umamusume.umaFetch import fetch_and_save_data, load_env_file

load_env_file()


def main() -> None:
    token = os.getenv("DISCORD_TOKEN", "").strip()
    if not token:
        raise RuntimeError("DISCORD_TOKEN is not set")

    fetch_and_save_data()

    intents = discord.Intents.default()
    intents.message_content = True

    client = UmaClient(intents=intents)

    @client.event
    async def on_ready() -> None:
        print(f"We have logged in as {client.user}")

    @client.event
    async def on_message(message: discord.Message) -> None:
        if message.author == client.user:
            return

        # For umamusume
        if message.content.startswith("/uma") and not message.content.startswith(
            "/umastat"
        ):
            await message.channel.send(embed=client.summary_embed)
        elif message.content.startswith("/umastat"):
            for embed in client.leaderboard_embeds:
                await message.channel.send(embed=embed)

    client.run(token)


if __name__ == "__main__":
    main()
