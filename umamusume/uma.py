import json
import unicodedata
from pathlib import Path

import discord


class UmaClient(discord.Client):
    def __init__(self, *, intents: discord.Intents) -> None:
        super().__init__(intents=intents)
        self.base_dir = Path(__file__).resolve().parent
        self.data = self._load_data()
        self.members = self.data.get("members", [])
        self.summary_embed = self.build_summary_embed()
        self.leaderboard_embeds = self.build_leaderboard_embeds()

    def _load_data(self) -> dict:
        with (self.base_dir / "result.json").open("r", encoding="utf-8") as file:
            return json.load(file)

    @staticmethod
    def _format_value(value: float) -> str:
        if abs(value) >= 1_000_000:
            return f"{value / 1_000_000:.1f}M"
        if abs(value) >= 1_000:
            return f"{value / 1_000:.1f}K"
        return f"{int(value)}"

    @staticmethod
    def _format_signed(value: float) -> str:
        sign = "+" if value >= 0 else ""
        return f"{sign}{UmaClient._format_value(value)}"

    @staticmethod
    def _normalize_name(name: str) -> str:
        text = unicodedata.normalize("NFKC", name or "")
        text = "".join(
            char for char in text if char not in {"\u200b", "\u200c", "\u200d"}
        )
        text = text.replace("［", "[").replace("］", "]")
        text = text.replace("　", " ")
        return text.strip()

    def _build_ascii_table(self, members: list[dict], limit: int = 30) -> str:
        sorted_members = sorted(
            members, key=lambda member: member.get("totalThisMonth", 0), reverse=True
        )
        visible_members = sorted_members[:limit]

        headers = ["Player", "Daily", "Plus", "Avg", "Total"]
        rows = [headers]
        for member in visible_members:
            rows.append(
                [
                    self._normalize_name(member.get("name", "Unknown"))[:18],
                    self._format_signed(member.get("daily", 0)),
                    self._format_signed(member.get("plus", 0)),
                    self._format_value(member.get("avg", 0)),
                    self._format_value(member.get("totalThisMonth", 0)),
                ]
            )

        widths = [max(len(str(row[i])) for row in rows) for i in range(len(headers))]

        def format_row(row: list[str]) -> str:
            return "  ".join(str(cell).ljust(widths[i]) for i, cell in enumerate(row))

        separator = "  ".join("-" * width for width in widths)
        table_lines = [format_row(rows[0]), separator]
        table_lines.extend(format_row(row) for row in rows[1:])
        return "```\n" + "\n".join(table_lines) + "\n```"

    def build_summary_embed(self) -> discord.Embed:
        members = self.members
        daily_total = sum(member.get("daily", 0) for member in members)
        daily_avg = daily_total / self.data.get("days_considered", 4)
        total_fans = sum(member.get("totalThisMonth", 0) for member in members)
        above_target = sum(1 for member in members if member.get("plus", 0) >= 0)
        below_target = len(members) - above_target

        top_performers = sorted(
            members, key=lambda member: member.get("daily", 0), reverse=True
        )[:3]
        top_performers_text = "\n".join(
            (
                f"🥇 {member['name']} {self._format_signed(member.get('daily', 0))}"
                if index == 0
                else (
                    f"🥈 {member['name']} {self._format_signed(member.get('daily', 0))}"
                    if index == 1
                    else f"🥉 {member['name']} {self._format_signed(member.get('daily', 0))}"
                )
            )
            for index, member in enumerate(top_performers)
        )

        embed = discord.Embed(
            title=f"📊 Uma Guts {self.data.get('date', 'Unknown')} Summary",
            color=discord.Color.blue(),
        )
        embed.add_field(
            name="📈 Performance",
            value=f"🟢 {above_target} above target\n🔴 {below_target} below target",
            inline=True,
        )
        embed.add_field(
            name="🏆 Top Performers",
            value=top_performers_text,
            inline=True,
        )
        embed.add_field(
            name="💰 Today's Results",
            value=f"**{self._format_value(daily_total)}** fans gained\n**{self._format_value(daily_avg)}** average/member",
            inline=True,
        )
        embed.add_field(
            name="📅 Overall Progress",
            value=f"**{self._format_value(daily_avg)}** daily avg\n**{self._format_value(total_fans)}** total fans",
            inline=True,
        )
        embed.set_footer(text="Fan counts as of 17:00 from uma.moe")
        return embed

    def build_leaderboard_embeds(self) -> list[discord.Embed]:
        sorted_members = sorted(
            self.members,
            key=lambda member: member.get("totalThisMonth", 0),
            reverse=True,
        )
        embeds = []
        chunk_size = 15
        for index, start in enumerate(
            range(0, len(sorted_members), chunk_size), start=1
        ):
            chunk = sorted_members[start : start + chunk_size]
            table = self._build_ascii_table(chunk, limit=len(chunk))
            embed = discord.Embed(
                title=f"📊 Leaderboard Part {index}",
                description=table,
                color=discord.Color.blue(),
            )
            embeds.append(embed)
        return embeds
