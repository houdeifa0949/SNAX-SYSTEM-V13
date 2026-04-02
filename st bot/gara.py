import asyncio
import sys

if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

# ... باقي الكود حقك


import discord
from discord.ext import commands
from discord.ui  import Button, View
import datetime
import json
import os
import asyncio
import random
import aiohttp
from discord import app_commands




# --- [الإعدادات الثابتة] ---
TOKEN = 'MTQ2ODI4MTMyMzE1OTI5MDA3Mw.GmDIHp.mKd9R8Vp3qbR1NNiopSAhR_8uFhFnNHlgKJh6E'
COMMANDS_ROOM_ID = 1467630008062443762
WELCOME_ROOM_ID = 1467629170002759904
RULES_ROOM_ID = 1467624385136558256
CHAT_ROOM_ID = 1467629326760677693
TICKET_ROOM_ID = 1467633246023192812
JAIL_ROOM_ID = 1469623883958321202
JAILED_ROLE_ID = 1469621846277357721
LEVEL_UP_ROOM_ID = 1467632759462691068 # روم اللفل

intents = discord.Intents.all()
bot = commands.Bot(command_prefix='.', intents=intents, help_command=None)

# --- [متغيرات نظام الأنتي سبام المضافة] ---
user_messages = {} 

# --- [نظام تخزين البيانات] ---

def load_data():
    if os.path.exists('server_data.json'):
        with open('server_data.json', 'r') as f:
            return json.load(f)
    return {}

def save_data(data):
    with open('server_data.json', 'w') as f:
        json.dump(data, f, indent=4)

# --- [كلاس زر الترجمة الذكي الموحد مع ميزة شرح العقوبات] ---

class TransView(View):
    def __init__(self, en_title, en_desc, ar_title, ar_desc, img_url=None, extra_buttons=None):
        super().__init__(timeout=None)
        self.en_title = en_title
        self.en_desc = en_desc
        self.ar_title = ar_title
        self.ar_desc = ar_desc
        self.img_url = img_url
        self.current_lang = "EN" # الحالة الافتراضية للرسالة
        
        # إضافة أزرار الروابط الإضافية أو زر العقوبات
        if extra_buttons:
            for label, url in extra_buttons:
                # التحقق إذا كان الزر مخصص لشرح العقوبات
                if url.lower() == "punish":
                    btn = Button(
                        label=label, 
                        style=discord.ButtonStyle.danger,
                        custom_id=f"punish_btn_{random.randint(1, 999999)}"
                    )
                    btn.callback = self.punish_explanation_callback
                    self.add_item(btn)
                else:
                    # إضافة زر رابط عادي
                    self.add_item(Button(label=label, url=url, style=discord.ButtonStyle.link))

    async def punish_explanation_callback(self, interaction: discord.Interaction):
        # الرسالة التي تظهر عند ضغط زر العقوبات (رسالة إمبيد بالإنجليزية)
        explanation_embed = discord.Embed(
            title="🚨 STRANGER-SYSTEM | PENALTY PROTOCOL",
            color=0xff0000,
            timestamp=datetime.datetime.utcnow()
        )
        
        explanation_embed.description = (
            "**Operational Notice regarding Rule Violations:**\n\n"
            "If a subject fails to adhere to the established server protocols, "
            "the following automated measures will be taken:\n\n"
            "● **Detention Unit (Jail):** The subject will be forcibly moved to the "
            "Isolation Cell (Jail Room) for a duration of **24 hours**.\n\n"
            "● **Role Suppression:** All standard permissions and roles will be "
            "revoked and replaced with the **Jailed Role**.\n\n"
            "● **Communication Blackout:** Access to all public chat and voice "
            "terminals will be restricted until the sentence is served.\n\n"
            "● **Manual Review:** Staff members reserve the right to extend "
            "or modify the isolation period based on the severity of the violation.\n\n"
            "*Compliance ensures your continued presence within the system.*"
        )
        
        explanation_embed.set_footer(text="Security Department - System Shield")
        
        # إرسال الرسالة بحيث يراها فقط الشخص الذي ضغط الزر (ephemeral)
        await interaction.response.send_message(embed=explanation_embed, ephemeral=True)

    @discord.ui.button(label=" العربية ⚑ ", style=discord.ButtonStyle.secondary, row=0)
    async def toggle_lang(self, interaction: discord.Interaction, button: Button):
        if self.current_lang == "EN":
            self.current_lang = "AR"
            button.label = " English "
            emb = discord.Embed(
                title=self.ar_title, 
                description=self.ar_desc, 
                color=0x8A2BE2
            )
        else:
            self.current_lang = "EN"
            button.label = "   Arabic "
            emb = discord.Embed(
                title=self.en_title, 
                description=self.en_desc, 
                color=0x8A2BE2
            )
            
        if self.img_url:
            emb.set_image(url=self.img_url)
            
        await interaction.response.edit_message(embed=emb, view=self)

# --- [كلاس الأزرار المطور للقائمة الرئيسية] ---
# --- [كلاس الأزرار المطور للقائمة الرئيسية - مع الصورة الأصلية] ---

class HelpView(View):
    def __init__(self, lang="EN"):
        super().__init__(timeout=None)
        self.purple = 0x8A2BE2 # اللون البنفسجي الأصلي
        self.lang = lang
        
        # الرابط المباشر للصورة التي تريد إظهارها في الإمبيد
        # استبدل هذا الرابط برابط الصورة المباشر الخاص بك (ينتهي بـ .png أو .jpg)
        self.image_url = "https://i.ibb.co/Rp2cvZbQ/158de4a5-dfd5-4735-ad26-c74c84d9508e.jpg" 

        # تحديث تسمية الزر عند بدء التشغيل بناءً على اللغة
        if self.lang == "EN":
            self.lang_btn.label = " Arabic  "
        else:
            self.lang_btn.label = " English  "

    @discord.ui.button(label=" Arabic ⚑ ", style=discord.ButtonStyle.secondary)
    async def lang_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        # إذا كانت اللغة الحالية إنجليزية، نحولها لعربي
        if self.lang == "EN":
            self.lang = "AR"
            button.label = " English  " # نغير اسم الزر للغة الثانية
            title_text = "**STRANGER TERMINAL | الواجهة العربية**"
            desc = (
                "من هنا يمكنك الوصول إلى كافة أوامر النظام.\n"
                "للحصول على خدمة كاملة من فريق كاغي دان.\n"
                "استخدم القائمة أدناه للوصول إلى أوامر البوت."
            )
        # إذا كانت عربية، نرجعها إنجليزية
        else:
            self.lang = "EN"
            button.label = " Arabic  "
            title_text = "**STRANGER TERMINAL | English Interface**"
            desc = (
                "From here you can access all the commands.\n"
                "For a complete Kagi Dan service interface.\n"
                "Use the menu below to access bot commands."
            )

        # أهم خطوة: إنشاء الإمبد الجديد باللون الأسود والصورة
        new_embed = discord.Embed(
            title=title_text,
            description=desc,
            color=0x000001 # لون المانجا الأسود
        )
        new_embed.set_image(url="https://i.ibb.co/Rp2cvZbQ/158de4a5-dfd5-4735-ad26-c74c84d9508e.jpg")
        new_embed.set_footer(text="布瑠部由良由良 | Status: Synchronized")

        # تحديث الرسالة الأصلية بالإمبد الجديد والزر المحدث
        await interaction.response.edit_message(embed=new_embed, view=self)

    # يمكنك إضافة أزرار الأقسام الأخرى هنا (Admin, General, etc.) بنفس الطريقة

    @discord.ui.button(label=" Administration  ", style=discord.ButtonStyle.secondary)
    async def admin_cmds(self, interaction: discord.Interaction, button: Button):
        if not interaction.user.guild_permissions.administrator:
            error_msg = "**Error: The command is encrypted and accessible only to administrators.**"
            return await interaction.response.send_message(error_msg, ephemeral=True)
            
        embed = discord.Embed(title="🛡 Administration Commands", color=self.purple)
        embed.description = (
            "`.ban`, `.unban`, `.kick`, `.mute`, `.unmute`, `.untimeout`,`.nick` "
            "`.jail`, `.unjail`, `.move`, `.clear`, `.role`, `.say`, "
            "`.embed`, `.dual`, `.mix`, `.button`, `.lock`, `.unlock`"
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)

    @discord.ui.button(label=" General  ", style=discord.ButtonStyle.secondary)
    async def general_cmds(self, interaction: discord.Interaction, button: Button):
        embed = discord.Embed(title="⚙ General & Info", color=self.purple)
        embed.description = "`.user`, `.server`, `.avatar`, `.roles`"
        await interaction.response.send_message(embed=embed, ephemeral=True)

    @discord.ui.button(label=" Social  ", style=discord.ButtonStyle.secondary)
    async def social_cmds(self, interaction: discord.Interaction, button: Button):
        embed = discord.Embed(title=" Social & Profile", color=self.purple)
        embed.description = "`.profile`, `.credits`, `.rep`, `.top`, `.rank`"
        await interaction.response.send_message(embed=embed, ephemeral=True)

    @discord.ui.button(label=" Others  ", style=discord.ButtonStyle.secondary)
    async def other_cmds(self, interaction: discord.Interaction, button: Button):
        embed = discord.Embed(title="🎵 Music & Colors", color=self.purple)
        embed.description = "`.play`, `.colors`, `.color`"
        await interaction.response.send_message(embed=embed, ephemeral=True)

# --- [الأحداث] ---



@bot.event
async def on_member_join(member):
    # نستخدم المعرف الموجود في السطر 33
    channel = bot.get_channel(WELCOME_ROOM_ID)
    if channel:
        # نص الترحيب المباشر (منشن حقيقي يرسل تنبيه)
        welcome_msg = (
            f"❖ **Welcome {member.mention} to STRANGER THING** ❖\n\n"
            f"📜 **Review Rules:** <#{RULES_ROOM_ID}>\n"
            f"💬 **Public Chat:** <#{CHAT_ROOM_ID}>\n"
            f"🎫 **Get Support:** <#{TICKET_ROOM_ID}>\n\n"
            f"**We hope you enjoy your time on our server!**"
        )
        
        try:
            await channel.send(welcome_msg)
        except Exception as e:
            print(f"❌ Error in Welcome: {e}")



@bot.event
async def on_message(message):
    if message.author.bot:
        return
        
    if not message.guild:
        return

    # --- [نظام الأنتي سبام] ---
    author_id = message.author.id
    now = datetime.datetime.now()
    if author_id not in user_messages:
        user_messages[author_id] = []
    
    user_messages[author_id].append(now)
    user_messages[author_id] = [msg_time for msg_time in user_messages[author_id] if (now - msg_time).total_seconds() < 5]
    
    if len(user_messages[author_id]) >= 3:
        if not message.author.guild_permissions.administrator:
            try:
                await message.author.timeout(datetime.timedelta(minutes=5), reason="Spamming")
                await message.channel.send(f"⚠️ {message.author.mention}, You have been given a 5-minute time-out due to spam.")
                user_messages[author_id] = [] 
                return
            except:
                pass

    # --- [نظام اللفل المضاف] ---
    data = load_data()
    uid = str(message.author.id)
    if uid not in data:
        data[uid] = {'credits': 0, 'rep': 0, 'xp': 0, 'level': 1}
    
    data[uid]['xp'] += random.randint(10, 20)
    xp = data[uid]['xp']
    lvl = data[uid].get('level', 1)
    
    # كل 500 XP يرتفع لفل
    if xp >= (lvl * 500):
        data[uid]['level'] = lvl + 1
        level_channel = bot.get_channel(LEVEL_UP_ROOM_ID)
        if level_channel:
            emb = discord.Embed(title="🆙 LEVEL UP", description=f"Congratulations {message.author.mention}, you reached **Level {lvl + 1}**!", color=0x8A2BE2)
            emb.set_thumbnail(url=message.author.display_avatar.url)
            await level_channel.send(embed=emb)
            
    save_data(data)
    # --- [نهاية نظام اللفل] ---
        
    await bot.process_commands(message)

# --- [1. Administration Commands] ---

@bot.command()
@commands.has_permissions(administrator=True)
async def mix(ctx, *, content):
    try:
        parts = content.split('|')
        
        en_t = parts[0].strip()
        en_d = parts[1].strip()
        ar_t = parts[2].strip()
        ar_d = parts[3].strip()
        
        img_input = parts[4].strip()
        img = img_input if img_input.lower() != "none" else None
        
        extra_btns = []
        btn_data = parts[5:]
        for i in range(0, len(btn_data), 2):
            if i + 1 < len(btn_data):
                extra_btns.append((btn_data[i].strip(), btn_data[i+1].strip()))
        
        emb = discord.Embed(title=en_t, description=en_d, color=0x8A2BE2)
        if img:
            emb.set_image(url=img)
        
        view = TransView(en_t, en_d, ar_t, ar_d, img, extra_buttons=extra_btns)
        
        await ctx.send(embed=emb, view=view)
        await ctx.message.delete()
        
    except Exception as e:
        error_text = "❌ **خطأ في التنسيق!**"
        await ctx.send(error_text, delete_after=10)

@bot.command()
@commands.has_permissions(administrator=True)
async def jail(ctx, member: discord.Member, *, reason="مخالفة القوانين"):
    jail_role = ctx.guild.get_role(JAILED_ROLE_ID)
    jail_channel = bot.get_channel(JAIL_ROOM_ID)
    
    if not jail_role:
        return await ctx.send("❌ Error: Jail role not found.")
        
    await member.add_roles(jail_role)
    await ctx.send(f"✅ **Subject {member.mention} has been isolated for 24 hours.**")
    
    if jail_channel:
        emb = discord.Embed(
            title="🚨 Isolation Cell", 
            description=f"**Inmate:** {member.mention}\n**Reason:** {reason}\n**Time:** 24h", 
            color=0xff0000
        )
        await jail_channel.send(embed=emb)
        
    await asyncio.sleep(86400) 
    
    if jail_role in member.roles:
        await member.remove_roles(jail_role)
        if jail_channel:
            await jail_channel.send(f"🔓 **Isolation protocol complete for {member.mention}.**")

@bot.command()
@commands.has_permissions(administrator=True)
async def unjail(ctx, member: discord.Member):
    jail_role = ctx.guild.get_role(JAILED_ROLE_ID)
    
    if jail_role in member.roles:
        await member.remove_roles(jail_role)
        await ctx.send(f"✅ **Subject {member.mention} has been manually released.**")
    else:
        await ctx.send("❌ This member is not in jail.")

@bot.command()
@commands.has_permissions(move_members=True)
async def move(ctx, member: discord.Member, channel: discord.VoiceChannel = None):
    if not member.voice:
        return await ctx.send("❌ Error: Member not in voice terminal.")
        
    target = channel or ctx.author.voice.channel
    if not target:
        return await ctx.send("❌ Error: Destination terminal not specified.")
        
    await member.move_to(target)
    await ctx.send(f"✅ **Subject {member.mention} moved to {target.name}.**")

@bot.command()
@commands.has_permissions(administrator=True)
async def button(ctx, *, content):
    try:
        parts = content.split('|')
        title = parts[0].strip()
        desc = parts[1].strip()
        
        emb = discord.Embed(title=title, description=desc, color=0x8A2BE2)
        view = View()
        
        btn_data = parts[2:]
        for i in range(0, len(btn_data), 2):
            label = btn_data[i].strip()
            url = btn_data[i+1].strip()
            view.add_item(Button(label=label, url=url, style=discord.ButtonStyle.link))
            
        await ctx.send(embed=emb, view=view)
        await ctx.message.delete()
    except:
        await ctx.send("❌ الاستخدام: `.button العنوان | الوصف | نص الزر | الرابط`", delete_after=10)

@bot.command()
@commands.has_permissions(administrator=True)
async def dual(ctx, *, content):
    try:
        parts = content.split('|')
        en_t = parts[0].strip()
        en_d = parts[1].strip()
        ar_t = parts[2].strip()
        ar_d = parts[3].strip()
        
        img = parts[4].strip() if len(parts) > 4 else None
        
        emb = discord.Embed(title=en_t, description=en_d, color=0x8A2BE2)
        if img:
            emb.set_image(url=img)
            
        await ctx.send(embed=emb, view=TransView(en_t, en_d, ar_t, ar_d, img))
        await ctx.message.delete()
    except:
        await ctx.send("❌ الاستخدام: `.dual عنوان EN | وصف EN | عنوان AR | وصف AR | رابط صورة`", delete_after=10)

@bot.command()
@commands.has_permissions(administrator=True)
async def embed(ctx, *, content):
    try:
        parts = content.split('|')
        title = parts[0].strip()
        desc = parts[1].strip()
        
        emb = discord.Embed(title=title, description=desc, color=0x8A2BE2)
        
        if len(parts) > 2:
            emb.set_image(url=parts[2].strip())
            
        emb.set_footer(text=f"Requested by {ctx.author.name}", icon_url=ctx.author.display_avatar.url)
        
        await ctx.send(embed=emb)
        await ctx.message.delete()
    except:
        await ctx.send("❌ الاستخدام: `.embed العنوان | الوصف | رابط الصورة`", delete_after=5)

@bot.command()
@commands.has_permissions(ban_members=True)
async def ban(ctx, member: discord.Member, *, reason=None):
    await member.ban(reason=reason)
    await ctx.send(f"✅ **{member.name}** has been banned.")

@bot.command()
@commands.has_permissions(ban_members=True)
async def unban(ctx, user_id: int):
    user = await bot.fetch_user(user_id)
    await ctx.guild.unban(user)
    await ctx.send(f"✅ **{user.name}** has been unbanned.")

@bot.command()
@commands.has_permissions(kick_members=True)
async def kick(ctx, member: discord.Member, *, reason=None):
    await member.kick(reason=reason)
    await ctx.send(f"✅ **{member.name}** has been kicked.")

@bot.command()
@commands.has_permissions(moderate_members=True)
async def mute(ctx, member: discord.Member, time: int = 60, *, reason=None):
    duration = datetime.timedelta(minutes=time)
    await member.timeout(duration, reason=reason)
    await ctx.send(f"🔇 **{member.mention}** has been muted for {time} minutes.")

@bot.command()
@commands.has_permissions(moderate_members=True)
async def untimeout(ctx, member: discord.Member):
    await member.timeout(None)
    await ctx.send(f"🔊 **{member.mention}** has been unmuted.")

@bot.command()
@commands.has_permissions(manage_channels=True)
async def lock(ctx):
    await ctx.channel.set_permissions(ctx.guild.default_role, send_messages=False)
    await ctx.send("🔒 **This channel has been locked.**")

@bot.command()
@commands.has_permissions(manage_channels=True)
async def unlock(ctx):
    await ctx.channel.set_permissions(ctx.guild.default_role, send_messages=True)
    await ctx.send("🔓 **This channel has been unlocked.**")

@bot.command()
@commands.has_permissions(manage_messages=True)
async def clear(ctx, amount: int = 10):
    await ctx.channel.purge(limit=amount + 1)
    await ctx.send(f"🗑️ Cleared `{amount}` messages.", delete_after=3)

@bot.command()
@commands.has_permissions(manage_roles=True)
async def role(ctx, member: discord.Member, role: discord.Role):
    if role in member.roles:
        await member.remove_roles(role)
        await ctx.send(f"❌ Removed role **{role.name}** from {member.mention}")
    else:
        await member.add_roles(role)
        await ctx.send(f"✅ Added role **{role.name}** to {member.mention}")

@bot.command()
@commands.has_permissions(administrator=True)
async def say(ctx, *, content):
    try:
        title, desc = content.split('|')
        emb = discord.Embed(title=title.strip(), description=desc.strip(), color=0x8A2BE2)
        await ctx.send(embed=emb)
        await ctx.message.delete()
    except:
        await ctx.send("❌ Use: `.say Title | Content`", delete_after=5)

# --- [2. General & Info] ---

@bot.command()
async def user(ctx, member: discord.Member = None):
    m = member or ctx.author
    embed = discord.Embed(title=f"User Information: {m.name}", color=0x8A2BE2)
    embed.add_field(name="ID", value=m.id, inline=True)
    embed.add_field(name="Joined Server", value=m.joined_at.strftime("%Y-%m-%d"), inline=True)
    embed.set_thumbnail(url=m.display_avatar.url)
    await ctx.send(embed=embed)

@bot.command()
async def server(ctx):
    g = ctx.guild
    embed = discord.Embed(title=f"Server Info: {g.name}", color=0x8A2BE2)
    embed.add_field(name="Members", value=g.member_count)
    embed.add_field(name="Owner", value=g.owner)
    embed.set_thumbnail(url=g.icon.url if g.icon else None)
    await ctx.send(embed=embed)

@bot.command()
async def avatar(ctx, member: discord.Member = None):
    m = member or ctx.author
    emb = discord.Embed(title=f"Avatar of {m.name}", color=0x8A2BE2)
    emb.set_image(url=m.display_avatar.url)
    await ctx.send(emb=emb)

# --- [3. Social & Economy + Level System Commands] ---

@bot.command()
async def credits(ctx, member: discord.Member = None):
    m = member or ctx.author
    data = load_data()
    bal = data.get(str(m.id), {}).get('credits', 0)
    await ctx.send(f"💰 **{m.name}**, balance is: `{bal}` credits.")

@bot.command()
async def rep(ctx, member: discord.Member):
    if member == ctx.author:
        return await ctx.send("❌ You can't give reputation to yourself.")
        
    data = load_data()
    uid = str(member.id)
    if uid not in data:
        data[uid] = {'credits': 0, 'rep': 0, 'xp': 0, 'level': 1}
        
    data[uid]['rep'] = data[uid].get('rep', 0) + 1
    save_data(data)
    await ctx.send(f"⭐ **{ctx.author.name}** gave +1 reputation to {member.mention}!")

@bot.command()
async def rank(ctx, member: discord.Member = None):
    if ctx.channel.id != COMMANDS_ROOM_ID:
        return await ctx.send(f"❌ {ctx.author.mention}, use this in <#{COMMANDS_ROOM_ID}>", delete_after=5)
    
    m = member or ctx.author
    data = load_data().get(str(m.id), {'credits': 0, 'rep': 0, 'xp': 0, 'level': 1})
    emb = discord.Embed(title=f"Rank: {m.name}", color=0x8A2BE2)
    emb.add_field(name="Level", value=data.get('level', 1))
    emb.add_field(name="XP", value=f"{data.get('xp', 0)} / {data.get('level', 1) * 500}")
    emb.set_thumbnail(url=m.display_avatar.url)
    await ctx.send(embed=emb)

@bot.command()
async def top(ctx):
    if ctx.channel.id != COMMANDS_ROOM_ID:
        return await ctx.send(f"❌ {ctx.author.mention}, use this in <#{COMMANDS_ROOM_ID}>", delete_after=5)
        
    data = load_data()
    sorted_data = sorted(data.items(), key=lambda x: x[1].get('xp', 0), reverse=True)
    emb = discord.Embed(title="🏆 Top 10 Members", color=0x8A2BE2)
    
    description = ""
    for i, (user_id, stats) in enumerate(sorted_data[:10], 1):
        user = bot.get_user(int(user_id))
        name = user.name if user else f"User {user_id}"
        description += f"**#{i}** | {name} - Level {stats.get('level', 1)}\n"
        
    emb.description = description
    await ctx.send(embed=emb)

@bot.command()
async def profile(ctx, member: discord.Member = None):
    m = member or ctx.author
    data = load_data().get(str(m.id), {'credits': 0, 'rep': 0, 'xp': 0, 'level': 1})
    
    embed = discord.Embed(title=f"Profile: {m.name}", color=0x8A2BE2)
    embed.add_field(name="Credits", value=data['credits'])
    embed.add_field(name="Reputation", value=data['rep'])
    embed.add_field(name="Level", value=data.get('level', 1))
    embed.set_thumbnail(url=m.display_avatar.url)
    
    await ctx.send(embed=embed)

@bot.command()
async def help(ctx):
    # التحقق من الروم الصحيح
    if ctx.channel.id != COMMANDS_ROOM_ID:
        err_msg = f"{ctx.author.mention} Error. Please use the command in <#{COMMANDS_ROOM_ID}>."
        return await ctx.send(err_msg)
    
    # إنشاء الإمبد بستايل المانجا (اللون الأسود)
    embed = discord.Embed(
        title="**Stinger Thing Server Main Help Menu**", 
        color=0x000001 # اللون الأسود الملكي
    )
    
    embed.description = (
        "From here you can access all the commands.\n"
        "For a complete Kagi Dan service interface.\n"
        "Use the menu below to access bot commands."
    )
    
    # إضافة الرابط المباشر للصورة (الذي استخرجناه قبل قليل)
    embed.set_image(url="https://i.ibb.co/Rp2cvZbQ/158de4a5-dfd5-4735-ad26-c74c84d9508e.jpg")
    
    # إضافة مقولة ميغومي في أسفل الإمبد (Footer)
    embed.set_footer(
        text="布瑠部由良由良 | With this treasure, I summon...", 
        icon_url=bot.user.display_avatar.url
    )
    
    # إرسال الرسالة مع الفيو الخاص بك
    await ctx.send(embed=embed, view=HelpView())
@bot.command(name="nick")
@commands.has_permissions(manage_nicknames=True)
async def admin_nickname(ctx, member: discord.Member, *, new_nickname: str = None):
    """تغيير الاسم المستعار لعضو: .nick @user الاسم الجديد"""
    try:
        await member.edit(nick=new_nickname)
        if new_nickname:
            await ctx.send(f"✅ Changed {member.mention}'s nickname to **{new_nickname}**.")
        else:
            await ctx.send(f"✅ Reset nickname for {member.mention}.")
    except Exception as e:
        await ctx.send(f"❌ Error: {e}")

# تأكد أن الكلاس يبدأ من بداية السطر تماماً (بدون مسافات قبله)
class StrangerRootView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.language = "en"  # اللغة الافتراضية
    # --- [ كلاس الواجهة الرئيسية - اضفه مع بقية الكلاسات في ملفك ] ---
# --- [ كلاس الواجهة الرئيسية - اضفه مع بقية الكلاسات في ملفك ] ---
class StrangerRootView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    # دالة موحدة لإنشاء التذاكر (دعم، شكاوى، توثيق)
    async def create_ticket(self, interaction: discord.Interaction, ticket_name: str):
        guild = interaction.guild
        user = interaction.user
        overwrites = {
            guild.default_role: discord.PermissionOverwrite(view_channel=False),
            user: discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True),
            guild.me: discord.PermissionOverwrite(view_channel=True, send_messages=True)
        }
        channel = await guild.create_text_channel(name=f"{ticket_name}-{user.name}", overwrites=overwrites)
        
        embed = discord.Embed(
            title=f"🎫 {ticket_name.upper()} SYSTEM",
            description=f"Welcome {user.mention} to your ticket.\nPlease describe your request and wait for the staff response.",
            color=0x8a2be2 # لون بنفسجي
        )
        embed.set_footer(text="Developed by snaX", icon_url=user.display_avatar.url)
        
        # زر إغلاق التذكرة داخل الروم الجديد
        view = discord.ui.View(timeout=None)
        close_btn = discord.ui.Button(label="Close Ticket", style=discord.ButtonStyle.danger)
        
        async def close_call(inter):
            await inter.response.send_message("This channel will be deleted in 5 seconds...")
            await asyncio.sleep(5)
            await inter.channel.delete()
            
        close_btn.callback = close_call
        view.add_item(close_btn)

        await channel.send(embed=embed, view=view)
        await interaction.response.send_message(f"✅ Your ticket has been opened: {channel.mention}", ephemeral=True)

    # --- الأزرار الأربعة في الرسالة الرئيسية ---

    @discord.ui.button(label="technical support", style=discord.ButtonStyle.primary, custom_id="root_supp")
    async def support_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.create_ticket(interaction, "support")

    @discord.ui.button(label="File a complaint", style=discord.ButtonStyle.danger, custom_id="root_comp")
    async def complaint_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.create_ticket(interaction, "complaint")

    @discord.ui.button(label="Verificationnnnnnnn", style=discord.ButtonStyle.success, custom_id="root_verify")
    async def verify_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.create_ticket(interaction, "verify")

# --- [ أمر إعداد اللوحة - اضفه مع الأوامر @bot.command ] ---
@bot.command()
@commands.has_permissions(administrator=True)
async def setup(ctx):
    embed = discord.Embed(
        title="--------------STRANGER SYSTEM PANEL--------------",
        description=(
            "1. **Respect:** Treat everyone    with kindness and respect.\n "
            "2. **No Spam:** Do not flood the channels with messages.\n"
            "3. **Support:** Use the dedicated buttons for any help needed.\n"
            "4. **Verification:** You must verify to access the full server.\n\n"
            "**Please use the buttons below to interact with our services.**"
        ),
        color=0x8a2be2 # اللون البنفسجي المطلوب
    )
    # بصمة المطور snaX باللون البنفسجي في الأسفل
    embed.set_footer(text="Developed by snaX", icon_url=bot.user.display_avatar.url)
    
    await ctx.send(embed=embed, view=StrangerRootView())


# --- [ كلاس النافذة المنبثقة للتقديم - STAFF APPLICATION MODAL ] ---

class StaffAppModal(discord.ui.Modal, title='STAFF APPLICATION FORM'):
    # الخانات المطلوبة بالإنجليزية كما طلبت
    name = discord.ui.TextInput(label='Full Name', placeholder='Enter your real name...', required=True)
    country = discord.ui.TextInput(label='Country', placeholder='Where are you from?', required=True)
    age = discord.ui.TextInput(label='Age', placeholder='How old are you?', min_length=2, max_length=2, required=True)
    experience = discord.ui.TextInput(label='Management Experience', style=discord.TextStyle.paragraph, placeholder='Describe your previous experience in staff teams...', required=True)
    benefits = discord.ui.TextInput(label='What can you provide us?', style=discord.TextStyle.paragraph, placeholder='How can you help our server grow?', required=True)

    async def on_submit(self, interaction: discord.Interaction):
        # ايدي روم الإدارة اللي طلبتها
        ADMIN_LOG_ROOM_ID = 1467628606498013419
        channel = interaction.guild.get_channel(ADMIN_LOG_ROOM_ID)
        
        if channel:
            embed = discord.Embed(title="📩 NEW STAFF APPLICATION", color=0x8a2be2)
            embed.set_thumbnail(url=interaction.user.display_avatar.url)
            embed.add_field(name="User", value=f"{interaction.user.mention} ({interaction.user.id})", inline=False)
            embed.add_field(name="Name", value=self.name.value, inline=True)
            embed.add_field(name="Country", value=self.country.value, inline=True)
            embed.add_field(name="Age", value=self.age.value, inline=True)
            embed.add_field(name="Experience", value=self.experience.value, inline=False)
            embed.add_field(name="Benefits", value=self.benefits.value, inline=False)
            embed.set_footer(text=f"Submitted at {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}")
            
            await channel.send(embed=embed)
            await interaction.response.send_message("✅ Your application has been sent to the administration. Please wait for a response.", ephemeral=True)
        else:
            await interaction.response.send_message("❌ Error: Admin channel not found. Please contact staff.", ephemeral=True)

# --- [ كلاس الزر الذي يفتح التقديم ] ---

class StaffApplyView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Apply for Staff", style=discord.ButtonStyle.primary, custom_id="staff_apply_btn", emoji="📝")
    async def apply_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(StaffAppModal())

# --- [ أمر إرسال لوحة التقديم ] ---

@bot.command()
@commands.has_permissions(administrator=True)
async def apply_panel(ctx):
    """أمر إرسال لوحة التقديم في الروم المخصص"""
    await ctx.message.delete()
    
    embed = discord.Embed(
        title="💼 STAFF RECRUITMENT",
        description=(
            "We are looking for creative and active members to join our staff team.\n\n"
            "**Requirements:**\n"
            "- Must be active daily.\n"
            "- Respect all members and staff.\n"
            "- Have a good understanding of server rules.\n\n"
            "If you think you are qualified, click the button below to apply."
        ),
        color=0x8a2be2
    )
    embed.set_image(url="https://i.ibb.co/gbwcFQp9/Gemini-Generated-Image-t2zs58t2zs58t2zs.png")
    embed.set_footer(text="Developed by snaX", icon_url=bot.user.display_avatar.url)
    
    await ctx.send(embed=embed, view=StaffApplyView())

# ======================================================
#            نظام مشغل فيديو الأنمي المباشر 🎬
# ======================================================
# --- [ نظام تشغيل فيديو MP4 المباشر - STRANGER CINEMA ] ---
    # ======================================================
#          نظام STRANGER CINEMA - GOGOANIME API
# ======================================================
# ======================================================
#          نظام STRANGER CINEMA - النسخة المستقرة
# ======================================================
# --- [ نظام STRANGER CINEMA - Slash Command Private ] ---

@bot.tree.command(name="watch", description="مشاهدة الأنمي داخل مشغل خاص بك فقط")
@app_commands.describe(anime_name="اسم الأنمي بالإنجليزية", episode_num="رقم الحلقة (اختياري)")
async def watch_private(interaction: discord.Interaction, anime_name: str, episode_num: str = "1"):
    """أمر المشاهدة الخاص: يظهر لك أنت فقط (Ephemeral)"""
    
    # الرد المبدئي لكي لا ينتهي وقت التفاعل (Private)
    await interaction.response.send_message("📡 **Stranger System: Preparing your private cinema...**", ephemeral=True)
    
    # تنظيف اسم الأنمي للبحث
    formatted_name = anime_name.lower().replace(" ", "-")
    watch_link = f"https://anitaku.to/{formatted_name}-episode-{episode_num}"
    
    async with aiohttp.ClientSession() as session:
        # جلب معلومات الأنمي من Jikan (المستقرة)
        async with session.get(f"https://api.jikan.moe/v4/anime?q={anime_name}&limit=1") as resp:
            data = await resp.json()
            
            if resp.status == 200 and data.get('data'):
                anime = data['data'][0]
                title = anime['title']
                image = anime['images']['jpg']['large_image_url']
                
                # إنشاء الإمبد البنفسجي الفخم
                embed = discord.Embed(
                    title=f"🎬 {title}",
                    description=f"✅ **الحلقة {episode_num} جاهزة للمشاهدة!**\nهذه الرسالة تظهر لك أنت فقط، استمتع بالمشاهدة السرية.",
                    color=0x8a2be2
                )
                embed.set_image(url=image)
                embed.set_footer(text="Stranger Cinema | Private Mode", icon_url=bot.user.display_avatar.url)

                # زر المشاهدة
                view = discord.ui.View()
                view.add_item(discord.ui.Button(label="📺 تشغيل الفيديو", url=watch_link, style=discord.ButtonStyle.link))
                
                # تحديث الرسالة الخاصة (التي لا يراها غيره)
                await interaction.edit_original_response(content=None, embed=embed, view=view)
            else:
                await interaction.edit_original_response(content="❌ **لم يتم العثور على الأنمي! تأكد من كتابة الاسم بالإنجليزية بشكل صحيح.**")

# --- [ سطر مهم جداً لمزامنة الأوامر / ] ---
@bot.event
async def on_ready():
    await bot.tree.sync() # هذا السطر يجعل الأوامر تظهر في قائمة السلاش (/)
    print(f"Logged in as {bot.user} | Commands Synced!")
# ======================================================
# ======================================================
# ======================================================
#            نظام مشاهدة الأنمي داخل الديسكورد
# ======================================================



# --- كود لعبة الثعبان (Snake Game) ---

class SnakeGame(View):
    def __init__(self, author):
        super().__init__(timeout=60)
        self.author = author
        self.width = 8
        self.height = 6
        self.snake = [[3, 2]]
        self.food = [4, 4]
        self.direction = [0, 1]
        self.score = 0
        self.game_over = False

    def create_board(self):
        board = [["⬛" for _ in range(self.width)] for _ in range(self.height)]
        board[self.food[1]][self.food[0]] = "🍎"
        for index, (x, y) in enumerate(self.snake):
            board[y][x] = "🐍" if index == 0 else "🟩"
        return "\n".join(["".join(row) for row in board])

    async def update_game(self, interaction: discord.Interaction):
        if interaction.user != self.author:
            return await interaction.response.send_message("هذه اللعبة ليست لك!", ephemeral=True)

        new_head = [self.snake[0][0] + self.direction[0], self.snake[0][1] + self.direction[1]]

        if (new_head[0] < 0 or new_head[0] >= self.width or 
            new_head[1] < 0 or new_head[1] >= self.height or 
            new_head in self.snake):
            self.game_over = True
            embed = discord.Embed(title="🎮 لعبة الثعبان", description=f"**انتهت اللعبة!**\nنقاطك: `{self.score}`", color=discord.Color.red())
            await interaction.response.edit_message(embed=embed, view=None)
            return

        self.snake.insert(0, new_head)
        if new_head == self.food:
            self.score += 1
            while True:
                self.food = [random.randint(0, self.width-1), random.randint(0, self.height-1)]
                if self.food not in self.snake: break
        else:
            self.snake.pop()

        embed = discord.Embed(title="🐍 لعبة الثعبان", description=self.create_board(), color=discord.Color.green())
        embed.set_footer(text=f"اللاعب: {self.author.name} | النقاط: {self.score}")
        await interaction.response.edit_message(embed=embed, view=self)

    @discord.ui.button(label="↑", style=discord.ButtonStyle.primary, row=0)
    async def up(self, interaction: discord.Interaction, button: Button):
        if self.direction != [0, 1]: self.direction = [0, -1]
        await self.update_game(interaction)

    @discord.ui.button(label="↓", style=discord.ButtonStyle.primary, row=1)
    async def down(self, interaction: discord.Interaction, button: Button):
        if self.direction != [0, -1]: self.direction = [0, 1]
        await self.update_game(interaction)

    @discord.ui.button(label="←", style=discord.ButtonStyle.primary, row=1)
    async def left(self, interaction: discord.Interaction, button: Button):
        if self.direction != [1, 0]: self.direction = [-1, 0]
        await self.update_game(interaction)

    @discord.ui.button(label="→", style=discord.ButtonStyle.primary, row=1)
    async def right(self, interaction: discord.Interaction, button: Button):
        if self.direction != [-1, 0]: self.direction = [1, 0]
        await self.update_game(interaction)

@bot.command()
async def snake(ctx):
    view = SnakeGame(ctx.author)
    embed = discord.Embed(title="🐍 لعبة الثعبان", description=view.create_board(), color=discord.Color.green())
    await ctx.send(embed=embed, view=view)

# --- كلاس اللعبة (Logic) ---
class FootballGame(discord.ui.View):
    def __init__(self, author):
        super().__init__(timeout=90)
        self.author = author
        self.shots_taken = 0
        self.goals = 0
        self.saves = 0
        self.max_shots = 5
        self.game_over = False
        self.angles = ["⬅️ يمين", "⬆️ وسط", "➡️ يسار"]

    def create_embed(self, title, description, color):
        embed = discord.Embed(title=title, description=description, color=color)
        embed.add_field(name="🥅 تسديدات", value=f"`{self.shots_taken}/{self.max_shots}`", inline=True)
        embed.add_field(name="⚽ أهداف", value=f"`{self.goals}`", inline=True)
        embed.add_field(name="🧤 صدات", value=f"`{self.saves}`", inline=True)
        return embed

    async def update_game(self, interaction: discord.Interaction, player_choice):
        if interaction.user != self.author:
            return await interaction.response.send_message("هذه المباراة ليست لك!", ephemeral=True)

        self.shots_taken += 1
        bot_choice = random.choice(self.angles)

        if player_choice == bot_choice:
            self.saves += 1
            title, desc, color = "🧤 صدة رائعة!", f"سددت **{player_choice}** والحارس صدها!", discord.Color.red()
        else:
            self.goals += 1
            title, desc, color = "⚽ جـوووووول!", f"سددت **{player_choice}** وهزت الشباك!", discord.Color.green()

        if self.shots_taken >= self.max_shots:
            final_embed = self.create_embed("🏆 النتيجة النهائية", f"انتهت المباراة بـ `{self.goals}` أهداف!", discord.Color.gold())
            await interaction.response.edit_message(embed=final_embed, view=None)
            self.stop()
            return

        await interaction.response.edit_message(embed=self.create_embed(title, desc, color), view=self)

    @discord.ui.button(label="⬅️ يمين", style=discord.ButtonStyle.primary)
    async def left(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.update_game(interaction, "⬅️ يمين")

    @discord.ui.button(label="⬆️ وسط", style=discord.ButtonStyle.primary)
    async def center(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.update_game(interaction, "⬆️ وسط")

    @discord.ui.button(label="➡️ يسار", style=discord.ButtonStyle.primary)
    async def right(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.update_game(interaction, "➡️ يسار")

# --- أمر التشغيل (Command) ---
@bot.command()
async def penalty(ctx):
    view = FootballGame(ctx.author)
    embed = view.create_embed("⚽ تحدي الضربات الترجيحية", "اختر زاوية التسديد!", discord.Color.blue())
    await ctx.send(embed=embed, view=view)
























bot.run(TOKEN)