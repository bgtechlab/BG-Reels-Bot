# BG-Reels-Bot

प्रोडक्ट पेज से 9:16 रील बनाकर YouTube Shorts, Instagram, Facebook और Pinterest पर डालता है। GitHub Actions पर चलता है। साइट: `bgtechlab.github.io/bgtech`

## कब चलता है (`.github/workflows/reels-bot.yml`)

- **ऑटो:** बाहरी ट्रिगर (workflow के मुताबिक Cloudflare Worker, कोड इस रिपो में नहीं) `auto=true` से चलाता है। दिसंबर 2026 में IST 07:00, 13:00, 21:00 के आसपास रन दिखे।
- **हाथ से:** Run workflow → `product_url`।

`static.yml` GitHub Pages deploy करता है।

## फ़ाइलें

| फ़ाइल | काम |
|---|---|
| `reels_bot.py` | scrape → AI स्क्रिप्ट → आवाज़ → वीडियो → YouTube → Buffer |
| `auto_product.py` | साइट की `data/products.json` से प्रोडक्ट चुनता है: पहले 30 दिन वाले नए, वे खत्म हों तो पुराने |
| `media_branch.py` | रील वीडियो को `media` branch में रखता है (हमेशा एक commit) |
| `yt_schedule.py` | publish के खाली time slot |
| `kokoro_voice.py` | मुख्य आवाज़ (Kokoro `hm_omega`, 1.25x); backup Edge TTS Madhur → gTTS |

State (बॉट खुद बदलता है): `reels_done.json`, `yt_slots/`, और `media` branch का `media/` (आख़िरी 20 रीलें, Buffer इन्हीं के लिंक लेता है; `static.yml` इसे Pages पर जोड़ता है)। `media` branch को हाथ से न हटाएँ, वरना Pages deploy फ़ेल होगा।

## Publish

YouTube और Buffer दोनों एक ही slot पर schedule होते हैं: `YT_SCHEDULE_TIMES` = 08:07, 14:07, 22:07 IST।

## Secrets (सिर्फ़ नाम)

`BUFFER_ACCESS_TOKEN`, `GEMINI_API_KEY`, `GEMINI_API_KEY_2`, `GROQ_API_KEY`, `YT_CLIENT_SECRETS_JSON`, `YT_TOKEN_JSON`, `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`

## मालूम समस्याएँ (2026-12-22 तक)

- YouTube `invalid_grant` = token एक्सपायर; `YT_TOKEN_JSON` दोबारा बनाएँ। OAuth ऐप "Testing" में हो तो 7 दिन में एक्सपायर होता है।
- YouTube फ़ेल पर Buffer सफल हो तो भी प्रोडक्ट done मान लिया जाता है, यानी YouTube पर वह दोबारा नहीं जाता।
- Gemini का क्रम: `gemini-3.5-flash-lite` → `gemini-3.1-flash-lite` → `gemini-3.6-flash`।
- Gemini `503` आम है; अब पहले Groq, फिर g4f आज़माया जाता है (g4f `402 No cake credits` दे रहा था)। सब फ़ेल हों तो template स्क्रिप्ट बनती है और आवाज़ backup वाली होती है।
- Pages लिंक तैयार होने से पहले Buffer को भेजा जा सकता है (log में `status=404` की चेतावनी)।
- रन हरा दिखे तब भी log या Telegram देखें।

सेटअप के पुराने निर्देश: `README_SETUP_reels.md`

## काम का इतिहास

- 2026-12-24: Gemini model का क्रम बदला, Flash-Lite पहले (मुफ़्त सीमा ज़्यादा)।
- 2026-12-22: Gemini के बाद Groq बैकअप जोड़ा (`bg-reels-bot-groq.patch` लागू किया)।
- 2026-12-25: Telegram link जाँचने वाला 5 मिनट का cron बंद किया। Auto (बाहरी ट्रिगर) और Run workflow पहले जैसे।
- 2026-12-27: रोज़ YouTube token जाँच जोड़ी (`yt-check.yml`)।
- 2027-01-01: नए प्रोडक्ट न हों तो पुराने की रील बनती है। वीडियो अब `main` की जगह `media` branch में (पुरानी history जस की तस है)। बंद पड़े Telegram steps, दोनों `telegram_check` फ़ाइलें, `.telegram_offset` और पुराना patch हटाए।
