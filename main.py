
import os
import discord
import aiohttp

from urllib.parse import urlparse
from discord import app_commands

TOKEN = os.environ["DISCORD_TOKEN"]

ALLOWED_HOSTS = {
    "auth.platorelay.com"
}

intents = discord.Intents.default()
client = discord.Client(intents=intents)
tree = app_commands.CommandTree(client)


async def check_key_url(url):
    parsed = urlparse(url)

    if parsed.scheme != "https":
        return "❌ ต้องเป็นลิงก์ HTTPS"

    if parsed.hostname not in ALLOWED_HOSTS:
        return "❌ รองรับเฉพาะ auth.platorelay.com"

    try:
        timeout = aiohttp.ClientTimeout(total=20)

        async with aiohttp.ClientSession(
            timeout=timeout
        ) as session:

            async with session.get(
                url,
                allow_redirects=True,
                max_redirects=5
            ) as response:

                final_host = urlparse(
                    str(response.url)
                ).hostname

                if final_host not in ALLOWED_HOSTS:
                    return "⚠️ เว็บไซต์เปลี่ยนเส้นทางไปโดเมนอื่น"

                if response.status != 200:
                    return f"❌ เว็บไซต์ตอบกลับ {response.status}"

                return (
                    "✅ เชื่อมต่อ Platorelay สำเร็จ\n"
                    "🌐 หน้าเว็บตอบกลับปกติ\n"
                    "🔐 หากต้องยืนยันตัวตนหรือผ่าน Checkpoint "
                    "กรุณาดำเนินการบนเว็บไซต์ด้วยตนเอง\n"
                    "ℹ️ บอทยังไม่ได้รับ Key"
                )

    except Exception:
        return "❌ เชื่อมต่อเว็บไซต์ไม่สำเร็จ"


@tree.command(
    name="check",
    description="ตรวจสอบลิงก์ Delta Key"
)
@app_commands.describe(url="ลิงก์ Platorelay")
async def check(
    interaction: discord.Interaction,
    url: str
):
    await interaction.response.defer(
        ephemeral=True
    )

    result = await check_key_url(url)

    await interaction.followup.send(
        result,
        ephemeral=True
    )


@client.event
async def on_ready():
    await tree.sync()
    print(f"Bot Online: {client.user}")


client.run(TOKEN)
