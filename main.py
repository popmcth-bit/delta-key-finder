import os
import re
import discord
import aiohttp

from urllib.parse import urlparse
from discord import app_commands
from bs4 import BeautifulSoup

TOKEN = os.environ["DISCORD_TOKEN"]

intents = discord.Intents.default()
client = discord.Client(intents=intents)
tree = app_commands.CommandTree(client)


async def check_key_url(url):
    parsed = urlparse(url)

    if parsed.scheme != "https" or not parsed.hostname:
        return "❌ กรุณาใส่ลิงก์ HTTPS ที่ถูกต้อง"

    try:
        timeout = aiohttp.ClientTimeout(total=15)

        async with aiohttp.ClientSession(
            timeout=timeout
        ) as session:

            async with session.get(
                url,
                allow_redirects=False
            ) as response:

                if response.status != 200:
                    return f"❌ เว็บไซต์ตอบกลับ {response.status}"

                if "text/html" not in response.headers.get(
                    "Content-Type", ""
                ):
                    return "❌ ลิงก์นี้ไม่ใช่หน้าเว็บ HTML"

                html = await response.text()
                soup = BeautifulSoup(html, "html.parser")

                for tag in soup(["script", "style"]):
                    tag.decompose()

                content = soup.get_text(" ", strip=True)

                if not content:
                    return "❌ ไม่พบข้อความในหน้าเว็บ"

                return (
                    "✅ ตรวจสอบหน้าเว็บสำเร็จ\n"
                    "⚠️ ไม่พบ API สำหรับอ่าน Key ที่ได้รับอนุญาต\n"
                    "กรุณาดำเนินการรับ Key บนเว็บไซต์ต้นทาง"
                )

    except Exception:
        return "❌ ไม่สามารถเชื่อมต่อเว็บไซต์ได้"


@tree.command(
    name="check",
    description="ตรวจสอบลิงก์ Delta Key"
)
@app_commands.describe(url="ลิงก์ Key ของ Delta")
async def check(
    interaction: discord.Interaction,
    url: str
):
    await interaction.response.defer(ephemeral=True)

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
