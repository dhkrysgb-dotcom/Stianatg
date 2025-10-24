import telebot
import requests
import re
from io import BytesIO
TokEn = "8311485905:AAGYR7ZGOIIQCjib5qVQkcxk9EX_trbFZco"
Yazan = telebot.TeleBot(TokEn)
Image = "https://t.me/StudEntimage1/12"
activated_groups = {}

class PinterestDownloader:
    def __init__(self):
        self.session = requests.Session()
        
    def _resolve_url(self, url):
        try:
            resp = self.session.get(url, headers={'User-Agent': 'Mozilla/5.0'}, allow_redirects=True)
            return resp.url
        except:
            return url

    def _extract_pin_id(self, url):
        patterns = [
            r"pinterest\.com/pin/(\d+)",
            r"pin\.it/(\w+)"
        ]
        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        return None

    def _fetch_pin_metadata(self, pin_id):
        api_url = "https://www.pinterest.com/resource/PinResource/get/"
        headers = {
            "X-Requested-With": "XMLHttpRequest",
            "User-Agent": "Mozilla/5.0",
            "X-Pinterest-PWS-Handler": f"www/pin/{pin_id}/feedback.js"
        }
        params = {
            "source_url": f"/pin/{pin_id}",
            "data": f'{{"options":{{"id":"{pin_id}","field_set_key":"auth_web_main_pin"}}}}'
        }
        resp = self.session.get(api_url, headers=headers, params=params)
        if resp.status_code == 200:
            data = resp.json()
            return data.get('resource_response', {}).get('data', {})
        return {}

    def _extract_media(self, pin_data):
        media_info = {'type': None, 'resources': []}
        
        if pin_data.get('videos'):
            video_versions = pin_data['videos'].get('video_list', {})
            for quality in ['V_EXP7', 'V_720P', 'V_480P']:
                if video_versions.get(quality):
                    media_info.update({'type': 'video', 'resources': [video_versions[quality]['url']]})
                    return media_info
        
        if pin_data.get('carousel_data'):
            slots = pin_data['carousel_data'].get('carousel_slots', [])
            urls = []
            for item in slots:
                img = item.get('images', {}).get('orig', {}).get('url')
                if img:
                    urls.append(img)
            if urls:
                media_info.update({'type': 'carousel', 'resources': urls})
                return media_info
        
        img = pin_data.get('images', {}).get('orig', {}).get('url')
        if img:
            media_info.update({'type': 'image', 'resources': [img]})
            return media_info
        
        return media_info

    def get_pinterest_media(self, url):
        resolved = self._resolve_url(url)
        pin_id = self._extract_pin_id(resolved)
        
        if not pin_id:
            return {"s": "ERROR"}
        
        try:
            pin_data = self._fetch_pin_metadata(pin_id)
            if not pin_data:
                return {"s": "ERROR"}
                
            media_info = self._extract_media(pin_data)
            if media_info['type']:
                return {"s": "OK", "m": [{"url": url, "type": media_info['type']} for url in media_info['resources']], "t": media_info['type']}
            return {"s": "ERROR"}
        except:
            return {"s": "ERROR"}

pinterest_dl = PinterestDownloader()

def is_admin(chat_id, user_id):
    try:
        member = Yazan.get_chat_member(chat_id, user_id)
        return member.status in ['administrator', 'creator']
    except:
        return False

def bot_can_send_messages(chat_id):
    try:
        bot_member = Yazan.get_chat_member(chat_id, Yazan.get_me().id)
        if hasattr(bot_member, 'can_send_messages'):
            return bot_member.can_send_messages
        return True
    except:
        return False

def dlmedia(url):
    try:
        if 'pinterest.com' in url or 'pin.it' in url:
            return pinterest_dl.get_pinterest_media(url)
            
        r = requests.post("https://www.clipto.com/api/youtube", json={"url": url}, timeout=30)
        if r.status_code == 200:
            data = r.json()
            if data.get('success') and not data.get('error'):
                return {"s": "OK", "m": data.get('medias', []), "t": data.get('type', 'single')}
        return {"s": "ERROR"}
    except Exception as e:
        return {"s": "ERROR"}

@Yazan.message_handler(commands=['start'])
def start(m):
    if m.chat.type == 'private':
        try:
            keyboard = telebot.types.InlineKeyboardMarkup()
            btn1 = telebot.types.InlineKeyboardButton("المطور", url="http://t.me/YvY_S/love")
            btn2 = telebot.types.InlineKeyboardButton("أضفني", url="https://t.me/innteraction1bot?startgroup=true")
            btn3 = telebot.types.InlineKeyboardButton("Nothing", url="https://t.me/xvv3v")
            keyboard.add(btn1, btn2)
            keyboard.add(btn3)
            
            try:
                Yazan.send_photo(
                    m.chat.id,
                    Image,
                    caption="↯︰اهلا بك في بوت Lacey\n\n↯︰بوت خاص لتحميل من مواقع التواصل . \n↯︰قم بإضافة البوت إلى مجموعتك أو قناتك\n↯︰سيتم تفعيل البوت تلقائياً",
                    reply_markup=keyboard
                )
            except:
                Yazan.send_message(
                    m.chat.id,
                    "↯︰اهلا بك في بوت Lacey\n\n↯︰بوت خاص لتحميل من مواقع التواصل . \n↯︰قم بإضافة البوت إلى مجموعتك أو قناتك\n↯︰سيتم تفعيل البوت تلقائياً",
                    reply_markup=keyboard
                )
        except Exception as e:
            print(f"Error in start: {e}")

@Yazan.message_handler(content_types=['text'], chat_types=['private'])
def handle_private(m):
    pass

@Yazan.message_handler(content_types=['new_chat_members'])
def handle_new_member(m):
    if any(member.id == Yazan.get_me().id for member in m.new_chat_members):
        try:
            if not bot_can_send_messages(m.chat.id):
                Yazan.leave_chat(m.chat.id)
                return
            
            user_link = f"<a href='tg://user?id={m.from_user.id}'>{m.from_user.first_name}</a>"
            
            if str(m.chat.id) in activated_groups:
                Yazan.send_message(m.chat.id, "⇜ المجموعة مفعله من قبل يالطيب")
            else:
                activated_groups[str(m.chat.id)] = True
                Yazan.send_message(m.chat.id, f"⇜ من 「 {user_link} 」 \n⇜ تم تفعيل المجموعة تلقائياً\n༄", parse_mode='HTML')
                
        except Exception as e:
            print(f"Error in new member: {e}")

@Yazan.message_handler(func=lambda m: m.text and m.chat.type in ['group', 'supergroup'])
def handle_group(m):
    text = m.text.strip()
    
    if text == "تعطيل":
        if is_admin(m.chat.id, m.from_user.id):
            if str(m.chat.id) in activated_groups:
                activated_groups[str(m.chat.id)] = False
                user_link = f"<a href='tg://user?id={m.from_user.id}'>{m.from_user.first_name}</a>"
                Yazan.reply_to(m, f"⇜ من 「 {user_link} 」 \n⇜ تم تعطيل المجموعة\n༄", parse_mode='HTML')
            else:
                Yazan.reply_to(m, "↯︰ البوت غير مفعل بالفعل . ")
        return
        
    if text == "تفعيل":
        if is_admin(m.chat.id, m.from_user.id):
            if str(m.chat.id) in activated_groups and activated_groups[str(m.chat.id)]:
                Yazan.reply_to(m, "⇜ المجموعة مفعله من قبل يالطيب")
            else:
                activated_groups[str(m.chat.id)] = True
                user_link = f"<a href='tg://user?id={m.from_user.id}'>{m.from_user.first_name}</a>"
                Yazan.reply_to(m, f"⇜ من 「 {user_link} 」 \n⇜ تم تفعيل المجموعة تلقائياً\n༄", parse_mode='HTML')
        return
    
    if str(m.chat.id) not in activated_groups or not activated_groups[str(m.chat.id)]:
        return
    
    urlmatch = re.search(r'(https?://[^\s]+)', text)
    if not urlmatch:
        return
    
    url = urlmatch.group(1)
    
    if 't.me' in url or 'telegram.org' in url:
        return
    
    if not bot_can_send_messages(m.chat.id):
        try:
            Yazan.reply_to(m, "↯︰لـيس لدي صلاحية ارسال . ")
        except:
            pass
        return
    
    try:
        msg = Yazan.reply_to(m, "↯︰ جار التحميل ")
    except:
        try:
            Yazan.reply_to(m, "↯︰لـيس لدي صلاحية ارسال . ")
        except:
            pass
        return
    
    res = dlmedia(url)
    if res["s"] != "OK":
        try:
            error_msg = "↯︰ خطأ في التحميل"
            if 'instagram.com' in url:
                error_msg = "↯︰ انستجرام غير مدعوم حالياً"
            Yazan.edit_message_text(error_msg, msg.chat.id, msg.message_id)
        except Exception as e:
            print(f"Error editing message: {e}")
        return

    if 'pinterest.com' in url or 'pin.it' in url:
        handle_pinterest(msg, res, m)
        return

    imgs = [x for x in res["m"] if x.get("type") == "image"]
    if imgs:
        sendimgs(msg, imgs, m)
        return

    vids = [x for x in res["m"] if x.get("type") == "video"]
    auds = [x for x in res["m"] if x.get("type") == "audio"]
    
    mt = None
    if 'صوت' in text:
        mt = 'audio'
    elif 'فيديو' in text:
        mt = 'video'
    
    if mt == 'audio' and auds:
        sendmedia(msg, auds[0], "audio", m)
    elif mt == 'video' and vids:
        sendmedia(msg, vids[0], "video", m)
    elif vids:
        sendmedia(msg, vids[0], "video", m)
    elif auds:
        sendmedia(msg, auds[0], "audio", m)
    else:
        try:
            Yazan.edit_message_text("↯︰ لم يتم العثور على وسائط", msg.chat.id, msg.message_id)
        except Exception as e:
            print(f"Error editing message: {e}")

def handle_pinterest(msg, res, org):
    try:
        media_list = res["m"]
        if not media_list:
            Yazan.edit_message_text("↯︰ خطأ في تحميل الوسائط", msg.chat.id, msg.message_id)
            return
            
        for media in media_list:
            try:
                content = requests.get(media["url"], timeout=30).content
                if media.get("type") == "video":
                    Yazan.send_video(org.chat.id, content, reply_to_message_id=org.message_id)
                else:
                    Yazan.send_photo(org.chat.id, content, reply_to_message_id=org.message_id)
            except Exception as e:
                print(f"Error sending pinterest media: {e}")
                continue
                
        Yazan.delete_message(msg.chat.id, msg.message_id)
    except Exception as e:
        try:
            Yazan.edit_message_text("↯︰ خطأ في إرسال الوسائط", msg.chat.id, msg.message_id)
        except:
            pass

def sendimgs(msg, imgs, org):
    try:
        for i in range(0, len(imgs), 10):
            batch = imgs[i:i+10]
            group = []
            
            for img in batch:
                try:
                    data = requests.get(img["url"], timeout=30).content
                    group.append(telebot.types.InputMediaPhoto(data))
                except Exception as e:
                    print(f"Error loading image: {e}")
                    continue
            
            if group:
                try:
                    Yazan.send_media_group(org.chat.id, group)
                except Exception as e:
                    print(f"Error sending media group: {e}")
        
        Yazan.delete_message(msg.chat.id, msg.message_id)
        
    except Exception as e:
        try:
            Yazan.edit_message_text("↯︰ خطأ في إرسال الصور", msg.chat.id, msg.message_id)
        except:
            pass

def sendmedia(msg, media, mt, org):
    try:
        content = requests.get(media["url"], timeout=30).content
        kb = telebot.types.InlineKeyboardMarkup()
        kb.add(telebot.types.InlineKeyboardButton("المطور", url="http://t.me/YvY_S/love"))
        
        if mt == "video":
            Yazan.send_video(org.chat.id, content, reply_to_message_id=org.message_id, reply_markup=kb)
        else:
            try:
                Imageimg = requests.get(Image, timeout=10).content
            except:
                Imageimg = None
                
            Yazan.send_audio(org.chat.id, content, reply_to_message_id=org.message_id, title="Lacey", performer="Bot", reply_markup=kb, thumb=Imageimg)        
        Yazan.delete_message(msg.chat.id, msg.message_id)        
    except Exception as e:
        print(f"Error sending media: {e}")
        try:
            Yazan.edit_message_text("↯︰ خطأ في إرسال الملف", msg.chat.id, msg.message_id)
        except:
            pass

Yazan.infinity_polling()