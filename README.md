# Zwe Htet Myat Graphic Designer Telegram Bot

ဒီ bot မှာ အောက်ပါအရာတွေ ပါဝင်ပါတယ်။

- Inline menu: အချက်အလက်၊ ဈေးနှုန်း၊ ဝန်ဆောင်မှု၊ Order တင်ရန်
- Order flow: အမည်၊ ဆက်သွယ်ရန်၊ ဝန်ဆောင်မှု၊ အသေးစိတ်၊ reference photo/file
- Admin ထံ order notification နှင့် reference file/photo ပို့ခြင်း
- SQLite database ထဲတွင် user နှင့် order အချက်အလက် သိမ်းခြင်း
- မသိတဲ့စာများအတွက် auto-reply

## ၁။ BotFather မှ token ရယူပါ

Telegram တွင် `@BotFather` ကိုဖွင့်ပြီး `/newbot` ပို့ပါ။ ရလာတဲ့ token ကို မမျှဝေပါနဲ့။

## ၂။ Admin chat ID ရယူပါ

Admin account ဖြင့် bot ကို `/start` ပို့ပြီး `@userinfobot` ကဲ့သို့ Telegram ID ပြပေးတဲ့ bot တစ်ခုမှ ကိုယ့် numeric ID ကိုရယူပါ။ Group သို့ notification ပို့မယ်ဆိုရင် group chat ID လိုအပ်ပါတယ်။

## ၃။ Run လုပ်ရန်

```bash
cd zwe-htet-myat-bot
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export BOT_TOKEN='BotFather မှရတဲ့ token'
export ADMIN_CHAT_ID='Admin ရဲ့ numeric chat ID'
python3 bot.py
```

`bot.db` ဖိုင်ကို မဖျက်ပါနဲ့။ အဲဒီထဲမှာ users နှင့် orders သိမ်းထားပါတယ်။

## ပြင်ဆင်ရန်နေရာများ

`bot.py` ထဲက `services`၊ `prices`၊ `contact` စာသားတွေကို ကိုယ့်ဝန်ဆောင်မှု/ဈေးနှုန်းအတိုင်း ပြင်နိုင်ပါတယ်။

## လုံခြုံရေး

- Token ကို code ထဲ မရေးပါနဲ့။ environment variable သုံးပါ။
- `bot.db` ကို public repository ထဲ မတင်ပါနဲ့။
- Production အတွက် process manager (ဥပမာ systemd, Docker သို့မဟုတ် managed hosting) သုံးပါ။
