import os
import json
import re
from datetime import datetime
from dotenv import load_dotenv
import discord
from discord.ext import commands
from keep_alive import keep_alive

# ----------------------------------------------------------------
# 1. LOAD ENVIRONMENT VARIABLES
# ----------------------------------------------------------------
load_dotenv()

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
WEBHOOK_CHANNEL_ID = os.getenv("WEBHOOK_CHANNEL_ID")

# ----------------------------------------------------------------
# 2. FIREBASE ADMIN SETUP (OPTIONAL)
# ----------------------------------------------------------------
db = None
service_account_path = os.getenv("FIREBASE_SERVICE_ACCOUNT_PATH", "./serviceAccountKey.json")

if os.path.exists(service_account_path):
    try:
        import firebase_admin
        from firebase_admin import credentials, firestore
        cred = credentials.Certificate(service_account_path)
        firebase_admin.initialize_app(cred)
        db = firestore.client()
        print("✅ [Firebase] Connected to Firebase Firestore successfully!")
    except Exception as e:
        print(f"⚠️ [Firebase Warning] Could not connect: {e}")
else:
    print(f"ℹ️ [Firebase] {service_account_path} not found. Syncing will be simulated in console.")

# ----------------------------------------------------------------
# 3. INTERACTIVE BUTTON VIEW FOR DISCORD
# ----------------------------------------------------------------
class SyncToWebView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None) # Persistent view

    @discord.ui.button(label="🔄 Import เข้าเว็บ azxc-c702a.web.app", style=discord.ButtonStyle.success, custom_id="sync_inventory_to_web")
    async def sync_button_callback(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer(ephemeral=True)

        try:
            message_embeds = interaction.message.embeds
            if not message_embeds:
                await interaction.followup.send("❌ ไม่พบข้อมูล Embed ในข้อความนี้", ephemeral=True)
                return

            embed = message_embeds[0]
            items_data = []
            user_id = "default_user"
            username = "Roblox Player"

            if embed.author and embed.author.name:
                username = embed.author.name

            # Find fields
            for field in embed.fields:
                if field.name and "UserID" in field.name:
                    user_id = field.value.strip()
                if field.name and "Raw Data" in field.name:
                    match = re.search(r"```json\s*([\s\S]*?)\s*```", field.value)
                    if match:
                        items_data = json.loads(match.group(1))

            now_str = datetime.now().strftime("%d/%m/%Y %H:%M:%S")

            payload = {
                "userId": user_id,
                "username": username,
                "items": items_data,
                "itemCount": len(items_data),
                "updatedAtFormatted": now_str
            }

            # Save to Firestore if available
            if db:
                db.collection("inventories").document(user_id).set(payload, merge=True)
                print(f"✅ [Firebase] Saved {len(items_data)} items for user {username}")
            else:
                print(f"ℹ️ [Simulation] Inventory payload:", json.dumps(payload, ensure_ascii=False, indent=2))

            # Response Embed
            res_embed = discord.Embed(
                title="✅ Sync ข้อมูลเข้าเว็บสำเร็จ!",
                description=f"นำข้อมูล Inventory ของ **{username}** จำนวน **{len(items_data)} รายการ** เข้าสู่ระบบเรียบร้อยแล้ว",
                color=0x2ecc71,
                timestamp=datetime.utcnow()
            )
            res_embed.add_field(name="🌐 เว็บไซต์", value="[azxc-c702a.web.app](https://azxc-c702a.web.app)", inline=True)
            res_embed.add_field(name="🕒 เวลาที่บันทึก", value=now_str, inline=True)
            res_embed.set_footer(text="Synced via Python 24/7 Discord Bot")

            await interaction.followup.send(embed=res_embed, ephemeral=True)

        except Exception as err:
            print(f"❌ Error during sync: {err}")
            await interaction.followup.send(f"❌ เกิดข้อผิดพลาดในการ Import: {err}", ephemeral=True)

# ----------------------------------------------------------------
# 4. DISCORD BOT SETUP
# ----------------------------------------------------------------
intents = discord.Intents.default()
intents.messages = True
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    print(f"🤖 [Python Bot] Logged in as {bot.user} (ID: {bot.user.id})")
    print("🌐 Keep-Alive web server is active on port 8080")
    print("READY TO RECEIVE ROBLOX INVENTORY WEBHOOKS 24/7!")
    bot.add_view(SyncToWebView())

@bot.event
async def on_message(message: discord.Message):
    # Avoid responding to self
    if message.author == bot.user:
        return

    # Filter channel if configured
    if WEBHOOK_CHANNEL_ID and str(message.channel.id) != str(WEBHOOK_CHANNEL_ID):
        await bot.process_commands(message)
        return

    # Check for Roblox Inventory Embeds
    if message.embeds:
        for embed in message.embeds:
            if embed.title and "Inventory Item Export" in embed.title:
                try:
                    view = SyncToWebView()
                    await message.reply(
                        content="👇 **กดปุ่มด้านล่างเพื่อ ซิงค์/Import ข้อมูลกระเป๋านี้เข้าสู่หน้าเว็บ:**",
                        view=view
                    )
                    print(f"✅ [Python Bot] Attached Import button to inventory message")
                except Exception as e:
                    print(f"❌ Could not reply with button: {e}")

    await bot.process_commands(message)

# ----------------------------------------------------------------
# 5. RUN KEEP-ALIVE SERVER AND BOT
# ----------------------------------------------------------------
if __name__ == "__main__":
    if not DISCORD_TOKEN:
        print("❌ ERROR: DISCORD_TOKEN is missing in .env file!")
        exit(1)

    # Start Flask Web Server in background for 24/7 UptimeRobot pinging
    keep_alive()

    # Start Bot
    bot.run(DISCORD_TOKEN)
