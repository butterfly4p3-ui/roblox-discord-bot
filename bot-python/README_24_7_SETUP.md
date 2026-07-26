# 🐍 วิธีทำให้ Discord Bot ออนไลน์ 24 ชั่วโมง (24/7 Uptime Guide)

คู่มือนี้จะสอนวิธินำ **Discord Bot ภาษา Python + Keep Alive Server** ขึ้นไปรันบนโฮสติ้งฟรี เพื่อให้บอทออนไลน์ตลอด 24 ชั่วโมงโดยไม่ต้องเปิดคอมพิวเตอร์ทิ้งไว้!

---

## 📁 ไฟล์ในโฟลเดอร์ `bot-python/`

* `main.py`: โค้ดหลักของ Discord Bot (Python `discord.py`)
* `keep_alive.py`: เว็บเซิร์ฟเวอร์ Flask (Port 8080) สำหรับให้บอทไม่หลับ
* `requirements.txt`: รายการแพ็กเกจไลบรารีสำหรับติดตั้ง
* `.env`: ไฟล์เก็บ Token และ API Key

---

## 🚀 ขั้นตอนการเปิดใช้งาน 24 ชั่วโมง (ฟรี 100%)

### วิธีที่ 1: ฝากบอทบน Render.com (แนะนำ - ง่ายและเสถียรที่สุด)
1. นำโฟลเดอร์ `bot-python` ขึ้น **GitHub Repository** ของคุณ
2. สมัครและเข้าสู่ระบบที่ [Render.com](https://render.com)
3. กด **New +** -> เลือก **Web Service**
4. เชื่อมต่อกับ GitHub Repo ของคุณ แล้วตั้งค่าดังนี้:
   * **Name:** `roblox-discord-bot`
   * **Runtime:** `Python 3`
   * **Build Command:** `pip install -r requirements.txt`
   * **Start Command:** `python main.py` (หรือ `gunicorn keep_alive:app`)
5. ไปที่หัวข้อ **Environment Variables** แล้วเพิ่ม:
   * `DISCORD_TOKEN` = `TOKEN_ของบอท`
   * `WEBHOOK_CHANNEL_ID` = `1530581931463544842`
6. กด **Create Web Service** -> บอทจะเริ่มทำงานออนไลน์ 24/7 ทันที!

---

### วิธีที่ 2: ใช้ Replit + UptimeRobot (ตามคลิป YouTube)
1. นำโค้ดทั้งหมดไปวางใน [Replit.com](https://replit.com) (สร้างเป็น Python Repl)
2. กด **Run** ด้านบน -> สังเกตหน้าต่างเว็บเล็กๆ (Webview) ด้านขวามือ จะมี URL เช่น `https://roblox-discord-bot.yourusername.repl.co`
3. ก๊อปปี้ URL นั้นไปที่เว็บไซต์ [UptimeRobot.com](https://uptimerobot.com)
4. กด **Add New Monitor**:
   * **Monitor Type:** `HTTP(s)`
   * **Friendly Name:** `Discord Bot 24/7`
   * **URL (or IP):** วาง URL จาก Replit
   * **Monitoring Interval:** `Every 5 minutes`
5. กด **Create Monitor** -> UptimeRobot จะยิงปิงไปหาบอททุก 5 นาที ทำให้บอทออนไลน์ 24 ชม. ตลอดเวลา!
