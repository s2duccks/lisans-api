```python
import discord
from discord import app_commands
import secrets
import string
import requests
import os

# Discord tokenını GitHub'a koymuyoruz.
# Render'da DISCORD_TOKEN olarak ekleyeceğiz.
TOKEN = os.environ["DISCORD_TOKEN"]

API_URL = "https://lisans-api-fsuw.onrender.com"

# Render Environment'taki ADMIN_SECRET ile aynı olmalı.
ADMIN_SECRET = os.environ["ADMIN_SECRET"]


def key_olustur():
    karakterler = string.ascii_uppercase + string.digits

    parca1 = ''.join(secrets.choice(karakterler) for _ in range(4))
    parca2 = ''.join(secrets.choice(karakterler) for _ in range(4))
    parca3 = ''.join(secrets.choice(karakterler) for _ in range(4))

    return f"{parca1}-{parca2}-{parca3}"


class MyClient(discord.Client):

    def __init__(self):
        intents = discord.Intents.default()
        super().__init__(intents=intents)

        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self):
        await self.tree.sync()


client = MyClient()


@client.event
async def on_ready():
    print(f"Bot aktif: {client.user}")


@client.tree.command(
    name="keyolustur",
    description="Tek kullanımlık lisans keyi oluşturur."
)
async def keyolustur(interaction: discord.Interaction):

    yeni_key = key_olustur()

    try:
        cevap = requests.post(
            f"{API_URL}/add-key",
            json={
                "secret": ADMIN_SECRET,
                "key": yeni_key
            },
            timeout=30
        )

        sonuc = cevap.json()

        if sonuc.get("success"):
            await interaction.response.send_message(
                f"🔑 **Yeni Key Oluşturuldu**\n\n"
                f"`{yeni_key}`\n\n"
                f"Durum: 🟢 Kullanılmadı"
            )
        else:
            await interaction.response.send_message(
                f"❌ Key kaydedilemedi.\n"
                f"API: `{sonuc.get('message', 'Bilinmeyen hata')}`"
            )

    except requests.exceptions.RequestException as e:
        await interaction.response.send_message(
            f"❌ API'ye bağlanılamadı.\n`{e}`"
        )

    except Exception as e:
        await interaction.response.send_message(
            f"❌ Hata oluştu.\n`{e}`"
        )


@client.tree.command(
    name="test",
    description="Botu test eder."
)
async def test(interaction: discord.Interaction):

    await interaction.response.send_message(
        "Bot çalışıyor ✅"
    )


client.run(TOKEN)
```
