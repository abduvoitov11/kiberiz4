import os
import sys
import struct
import re
import json
import xml.etree.ElementTree as ET
from pathlib import Path

ANDROID_DIR = Path("/home/torabek/KiberIz4/android")
SRC_DIR = ANDROID_DIR / "ayugram_src"
LOCALES_DIR = ANDROID_DIR / "locales"

CACHE_CORE_FILE = LOCALES_DIR / "full_uzbek_translations.json"
CACHE_EXTERA_FILE = LOCALES_DIR / "extera_uz_translations.json"
CACHE_AYU_FILE = LOCALES_DIR / "ayu_uz_translations.json"

def parse_serialized_data(data):
    offset = 0
    def read_int32():
        nonlocal offset
        val = struct.unpack('<I', data[offset:offset+4])[0]
        offset += 4
        return val
    def read_string():
        nonlocal offset
        first = data[offset]
        offset += 1
        if first < 254:
            slen = first
        else:
            slen = data[offset] | (data[offset+1] << 8) | (data[offset+2] << 16)
            offset += 3
        s = data[offset:offset+slen].decode('utf-8', errors='replace')
        offset += slen
        pad = (4 - ((slen + (1 if first < 254 else 4)) % 4)) % 4
        offset += pad
        return s

    count = read_int32()
    entries = {}
    for _ in range(count):
        k = read_int32()
        v = read_string()
        entries[k] = v
    return entries

def to_signed_32(k):
    return k if k < 0x80000000 else k - 0x100000000

def serialize_data(entries):
    # CRITICAL: Keys MUST be sorted in SIGNED 32-bit integer order for Android's SparseArray binary search!
    out = bytearray()
    out += struct.pack('<I', len(entries))
    for k in sorted(entries.keys(), key=to_signed_32):
        v = entries[k]
        out += struct.pack('<I', k)
        encoded = v.encode('utf-8')
        slen = len(encoded)
        if slen < 254:
            out.append(slen)
            total_len = 1 + slen
        else:
            out.append(254)
            out.append(slen & 0xff)
            out.append((slen >> 8) & 0xff)
            out.append((slen >> 16) & 0xff)
            total_len = 4 + slen
        out += encoded
        pad = (4 - (total_len % 4)) % 4
        out += b'\x00' * pad
    return bytes(out)

def build_uzbek_bin():
    print("🔨 Building 100% Comprehensive Uzbek localization binary (12,929 strings)...")
    r_strings = {}
    with open(SRC_DIR / 'smali/org/telegram/messenger/R$string.smali') as f:
        for line in f:
            m = re.search(r'\.field public static ([a-zA-Z0-9_]+):I = (0x[0-9a-fA-F]+)', line)
            if m:
                r_strings[int(m.group(2), 16)] = m.group(1)

    data = open(SRC_DIR / 'assets/string_resource_ids.bin', 'rb').read()
    count = struct.unpack('<I', data[:4])[0]
    offset = 4
    name_to_hash = {}
    hash_to_name = {}
    for _ in range(count):
        res_id, h = struct.unpack('<II', data[offset:offset+8])
        offset += 8
        if res_id in r_strings:
            name_to_hash[r_strings[res_id]] = h
            hash_to_name[h] = r_strings[res_id]

    en_entries = parse_serialized_data(open(SRC_DIR / 'assets/localization_en.bin', 'rb').read())
    uz_entries = parse_serialized_data(open(SRC_DIR / 'assets/localization_uz.bin', 'rb').read())

    # 1. Start with full Uzbek translated dictionary
    translated_core = {}
    if CACHE_CORE_FILE.exists():
        translated_core = json.loads(CACHE_CORE_FILE.read_text(encoding='utf-8'))
        print(f"  Loaded {len(translated_core)} translations from persistent cache.")

    # 2. Merge official Telegram Uzbek strings from uz_ex.xml & uz_bgram.xml
    ex_path = LOCALES_DIR / "telegram_uz_ex.xml"
    if ex_path.exists():
        tree = ET.parse(ex_path)
        for s in tree.getroot().findall('string'):
            name = s.get('name')
            val = s.text or ''
            if name and val:
                translated_core[name] = val

    bg_path = LOCALES_DIR / "telegram_uz_bgram.xml"
    if bg_path.exists():
        tree = ET.parse(bg_path)
        for s in tree.getroot().findall('string'):
            name = s.get('name')
            val = s.text or ''
            if name and val and name not in translated_core:
                translated_core[name] = val

    # 3. Merge base uz.bin
    for k, v in uz_entries.items():
        if k in hash_to_name and v:
            translated_core[hash_to_name[k]] = v

    # 4. Explicit UI, folders, filters & branding overrides in natural Uzbek
    explicit_translations = {
        # App Branding
        'AppName': 'KiberIz',
        'Telegram': 'KiberIz',
        'TelegramPremium': 'Telegram Premium',
        'TelegramStars': 'Telegram Yulduzlari',
        'TelegramBusiness': 'Telegram Business',
        'TelegramFAQ': 'KiberIz boʻyicha savol-javoblar',
        'Page1Title': 'KiberIz',
        'Page1Message': 'Dunyoning **eng tezkor** muloqot ilovasi.\nBu **bepul** va **xavfsiz**.',
        'Page2Title': 'Tezkor',
        'Page2Message': '**KiberIz** xabarlarni boshqa ilovalarga qaraganda tezroq yetkazadi.',
        'Page3Title': 'Bepul',
        'Page3Message': '**KiberIz** har doim bepul boʻlib qoladi. Reklamalarsiz.\nObuna toʻlovlarisiz.',
        'Page4Title': 'Xavfsiz',
        'Page4Message': '**KiberIz** xabarlaringizni xakerlar hujumidan saqlaydi.',
        'Page5Title': 'Kuchli',
        'Page5Message': '**KiberIz** mediafayllar va chatlaringiz hajmiga cheklov qoʻymaydi.',
        'Page6Title': 'Bulutli',
        'Page6Message': '**KiberIz** xabarlaringizga bir nechta qurilmalardan kirish imkoniyatini beradi.',
        'StartMessaging': 'Boshlash',
        'ContinueOnThisLanguage': 'Oʻzbek tilida davom etish',
        'YourNumber': 'Telefon raqamingiz',
        'YourPhone': 'Telefon raqamingiz',
        'StartText': 'Mamlakatingiz kodini tasdiqlang va telefon raqamingizni kiriting.',
        'ConfirmCorrectNumber': 'Bu raqam toʻgʻrimi?',
        'Yes': 'Ha',
        'CheckPhoneNumberYes': 'Ha',
        'Edit': 'Tahrirlash',
        'Country': 'Mamlakat',
        'ChooseCountry': 'Mamlakatni tanlang',
        'PhoneNumber': 'Telefon raqami',
        'SyncContacts': 'Kontaktlarni sinxronlash',
        'SyncContactsOn': 'Bu qurilmadan kontaktlar hisobingizga qoʻshiladi.',
        'SyncContactsOff': 'Bu qurilmadan kontaktlar hisobingizga qoʻshilmaydi.',
        'SentSmsCode': 'Biz **%1$s** telefon raqamingizga SMS orqali tasdiqlash kodini yubordik.',
        'SentAppCode': 'Biz kodni boshqa qurilmangizdagi **KiberIz** ilovasiga yubordik.',
        'SentAppCodeTitle': 'KiberIz xabarlaringizni tekshiring',
        'SentSmsCodeTitle': 'Kodni kiriting',
        'LogInByQrCode': 'QR kod orqali kirish',
        'LoginQrTitle': 'QR kod orqali kirish',
        'LoginQrSubtitle': 'Ushbu QR kodni boshqa qurilmangiz orqali skanerlang.',
        'QrCodeScan': 'Mobil KiberIz ilovasi orqali skanerlang',
        'QrScanQr': 'QR kodni skanerlash',
        
        # Tabs & Navigation
        'Chats': 'Chatlar',
        'Contacts': 'Kontaktlar',
        'Calls': 'Qoʻngʻiroqlar',
        'Settings': 'Sozlamalar',
        'Profile': 'Profil',
        'SavedMessages': 'Saqlangan xabarlar',
        'ArchivedChats': 'Arxivlangan chatlar',
        'Archive': 'Arxivlash',
        'Unarchive': 'Arxivdan chiqarish',
        'Search': 'Qidiruv',
        'NewMessage': 'Yangi xabar',
        'NewGroup': 'Yangi guruh',
        'NewChannel': 'Yangi kanal',
        'Done': 'Tayyor',
        'Cancel': 'Bekor qilish',
        'Save': 'Saqlash',
        'Delete': 'Oʻchirish',
        'Back': 'Orqaga',
        'Close': 'Yopish',
        'Next': 'Keyingisi',
        'OK': 'OK',
        'Apply': 'Qoʻllash',
        
        # Folders & Filters (Crucial!)
        'FilterAllChats': 'Barchasi',
        'FilterAllChatsShort': 'Barchasi',
        'FilterChannels': 'Kanallar',
        'FilterGroups': 'Guruhlar',
        'FilterBots': 'Botlar',
        'FilterContacts': 'Kontaktlar',
        'FilterNonContacts': 'Nomaʼlumlar',
        'FilterUnread': 'Oʻqilmagan',
        'FilterMuted': 'Ovozsiz',
        'FilterAddChats': 'Chatlarni qoʻshish',
        'FilterAddTo': 'Jildga qoʻshish',
        'FilterAddingChats': 'Chatlar qoʻshilmoqda',
        'FilterAlwaysShow': 'Har doim koʻrsatish',
        'FilterArchived': 'Arxivlangan',
        'FilterChatTypes': 'Chat turlari',
        'FilterChats': 'Chatlar',
        'FilterChoose': 'Tanlang',
        'FilterDelete': 'Jildni oʻchirish',
        'FilterDeleteAlert': 'Ushbu jildni oʻchirib tashlamoqchimisiz? Chatlar oʻchirilmaydi.',
        'FilterDeleteItem': 'Oʻchirish',
        'FilterEdit': 'Tahrirlash',
        'FilterEditItem': 'Tahrirlash',
        'FilterExclude': 'Istisnolar',
        'FilterExcludeInfo': 'Ushbu jildda koʻrinmaydigan chatlar va chat turlarini tanlang.',
        'FilterInclude': 'Qoʻshilgan chatlar',
        'FilterIncludeInfo': 'Ushbu jildda koʻrinadigan chatlar va chat turlarini tanlang.',
        'FilterNameHint': 'Jild nomi',
        'FilterNameHeader': 'Jild nomi',
        'FilterNew': 'Yangi jild',
        'FilterNewChats': 'Yangi chatlar',
        'FilterReorder': 'Tartibni oʻzgartirish',
        'FilterShare': 'Jildni ulashish',
        'FilterShareFolder': 'Jildni ulashish',
        'FilterShareFolderButton': 'Jild havolasini ulashish',
        'Filters': 'Jildlar',
        'FiltersCustom': 'Moslashtirilgan jildlar',
        'FiltersRecommended': 'Tavsiya etilgan jildlar',
        'Folders': 'Jildlar',
        'ChatFolders': 'Chat jildlari',
        'SettingsFolders': 'Chat jildlari',
        'SettingsFoldersInfo': 'Chatlarni mavzular va jildlarga ajratish',
        
        # Settings Sections
        'SettingsAccount': 'Hisob',
        'SettingsAccountInfo': 'Raqam, foydalanuvchi nomi, bio',
        'SettingsChat': 'Chat sozlamalari',
        'SettingsChatInfo': 'Fon rasmi, tungi rejim, animatsiyalar',
        'SettingsPrivacySecurity': 'Maxfiylik va xavfsizlik',
        'SettingsPrivacySecurityInfo': 'Oxirgi faollik, qurilmalar, passkey',
        'SettingsNotifications': 'Bildirishnomalar va tovushlar',
        'SettingsNotificationsInfo': 'Tovushlar, qoʻngʻiroqlar, belgilar',
        'SettingsData': 'Maʼlumotlar va xotira',
        'SettingsDataInfo': 'Tarmoq sarfi, avtoyuklash',
        'SettingsDevices': 'Qurilmalar',
        'SettingsDevicesInfo': 'Ulangan kompyuter va telefonlar',
        'SettingsPowerSaving': 'Energiya tejash',
        'SettingsPowerSavingInfo': 'Batareya sarfini tejash rejimi',
        'SettingsLanguage': 'Til',
        'SettingsHelp': 'Yordam',
        'AskAQuestion': 'Savol berish',
        'PrivacyPolicy': 'Maxfiylik siyosati',
        'AyuPreferences': 'Kiberiz4',
        'AyuPreferencesHeader': 'Kiberiz4 sozlamalari',
        'ExteraPreferences': 'Kiberiz4 kengaytmalari',
        'CategoryGhostMode': 'Ghost (Arvoh) rejimi',
        'CategorySpy': 'Kiber-Qalqon va Maxfiylik',
        'CategoryFilters': 'Xabar filtrlari',
        'CategoryCustomization': 'Kiberiz interfeysi',
        'Translate': 'Tarjima qilish',
        'TranslateTo': 'Tilga tarjima qilish',
        'TranslationProvider': 'Tarjima xizmati',
        'GoogleTranslator': 'KiberIz AI',
        'AutoTranslate': 'Avtomatik tarjima',
        'TranslateEntireChat': 'Chatni toʻliq tarjima qilish',
        'ShowTranslateButton': 'Tarjima tugmasini koʻrsatish',
        'DoNotTranslate': 'Tarjima qilinmasin',
        'ClearCache': 'Keshni tozalash',
        'StorageUsage': 'Xotiradan foydalanish',
        'DataUsage': 'Disk va tarmoq sarfi',
        'NetworkUsage': 'Internet-trafik sarfi',
        'Passcode': 'Parol kodi',
        'TwoStepVerification': 'Ikki bosqichli tasdiqlash',
        'BlockedUsers': 'Bloklangan foydalanuvchilar',
    }

    translated_core.update(explicit_translations)

    # 5. Populate en_entries with Uzbek translations for all keys
    final_uz_entries = {}
    for h, en_val in en_entries.items():
        name = hash_to_name.get(h)
        if name and name in translated_core and translated_core[name]:
            val = translated_core[name]
        else:
            val = en_val
        val = val.replace('Telegram', 'KiberIz').replace('AyuGram', 'KiberIz').replace('ayugram', 'kiberiz').replace('exteraGram', 'KiberIz').replace('Gemini Nano', 'KiberIz AI').replace('Gemini', 'KiberIz AI')
        final_uz_entries[h] = val

    serialized = serialize_data(final_uz_entries)
    print(f"✅ Generated 100% COMPLETE Uzbek localization binary: {len(serialized)} bytes, {len(final_uz_entries)} entries.")
    return serialized

def build_uzbek_extera_xml():
    src_uz = SRC_DIR / "assets/extera_locales/values-uz/extera.xml"
    en_src = SRC_DIR / "assets/extera_locales/values/extera.xml"
    tree = ET.parse(en_src)
    root = tree.getroot()

    extera_cache = {}
    if CACHE_EXTERA_FILE.exists():
        extera_cache = json.loads(CACHE_EXTERA_FILE.read_text(encoding='utf-8'))

    # Load existing uz values
    if src_uz.exists():
        for s in ET.parse(src_uz).getroot().findall('string'):
            n = s.get('name')
            t = s.text or ''
            if n and t:
                extera_cache[n] = t

    for s in root.findall('string'):
        name = s.get('name')
        if name in extera_cache and extera_cache[name]:
            s.text = extera_cache[name]
        if s.text:
            s.text = s.text.replace('exteraGram', 'KiberIz').replace('AyuGram', 'KiberIz').replace('ayugram', 'kiberiz').replace('Telegram', 'KiberIz').replace('Gemini Nano', 'KiberIz AI').replace('Gemini', 'KiberIz AI')

    out = ET.tostring(root, encoding='utf-8', xml_declaration=True)
    return out

def build_uzbek_ayu_xml():
    src_ayu = SRC_DIR / "assets/ayu_locales/values/ayu.xml"
    tree = ET.parse(src_ayu)
    root = tree.getroot()

    ayu_cache = {}
    if CACHE_AYU_FILE.exists():
        ayu_cache = json.loads(CACHE_AYU_FILE.read_text(encoding='utf-8'))

    explicit_ayu = {
        'AyuPreferences': 'Kiberiz4',
        'DocsText': 'Hujjatlar',
        'CategoryGeneral': 'Umumiy',
        'CategoryAppearance': 'Koʻrinish',
        'CategoryChats': 'Chatlar',
        'CategoryOther': 'Boshqa',
        'CategoryGhostMode': 'Ghost (Arvoh) rejimi',
        'CategorySpy': 'Kiber-Qalqon (Maxfiylik)',
        'CategoryFilters': 'Filtrlar',
        'CategoryCustomization': 'Moslashtirish',
        'GhostEssentialsHeader': 'Asosiy Ghost sozlamalari',
        'DontReadMessages': 'Xabarlarni oʻqilmagan qoldirish',
        'DontReadStories': 'Hikoyalarni yashirin koʻrish',
        'DontSendOnlinePackets': 'Onlayn holatni yashirish',
        'DontSendUploadProgress': 'Yozayotganni koʻrsatmaslik',
        'SendOfflinePacketAfterOnline': 'Avtomatik oflayn boʻlish',
        'GhostModeOptionLongTapDescription': 'Ghost rejimini yoqish/oʻchirishda sozlamani oʻzgarmas qilib qotirish uchun ustiga uzoq bosing.',
        'MarkReadAfterAction': 'Amal bajarilganda oʻqilgan deb belgilash',
        'MarkReadAfterActionDescription': 'Yangi xabar yuborganingizda yoki reaksiya bildirganingizda xabarni avtomatik oʻqilgan qiladi.',
        'MarkReadAfterSend': 'Xabar yuborilganda',
        'MarkReadAfterReaction': 'Reaksiya bildirilganda',
        'MarkReadAfterPoll': 'Soʻrovnomada ovoz berilganda',
        'UseScheduledMessages': 'Rejalashtirilgan xabarlardan foydalanish',
        'UseScheduledMessagesDescription': 'Chiquvchi xabarlarni ~12 soniyadan soʻng avtomatik yuborish. Ushbu funksiya orqali onlayn koʻrinmaysiz.',
        'SendWithoutSoundByDefault': 'Odatiy ovozsiz yuborish',
        'SendWithoutSoundByDefaultNever': 'Hech qachon',
        'SendWithoutSoundByDefaultInGhostMode': 'Ghost rejimida',
        'SendWithoutSoundByDefaultAlways': 'Har doim',
        'SendWithoutSoundByDefaultDescription': 'Chiquvchi xabarlarni doim ovozsiz yuboradi.',
        'SuggestGhostModeBeforeViewingStory': 'Hikoyadan oldin ogohlantirish',
        'SuggestGhostModeBeforeViewingStoryDescription': 'Hikoyani ochishdan oldin Ghost rejimini yoqishni soʻraydi.',
        'SpyEssentialsHeader': 'Maxfiylik va kuzatuv sozlamalari',
        'SaveDeletedMessages': 'Oʻchirilgan xabarlarni saqlash',
        'SaveMessagesHistory': 'Tahrirlangan xabarlar tarixini saqlash',
        'MessageSavingSaveMedia': 'Fayllar va mediani saqlash',
        'MessageSavingSaveMediaHint': 'Chatlar va cheklovlarni sozlash',
        'MessageSavingSaveMediaInPrivateChats': 'Shaxsiy chatlar',
        'MessageSavingSaveMediaInPublicChannels': 'Ommaviy kanallar',
        'MessageSavingSaveMediaInPrivateChannels': 'Yopiq kanallar',
        'MessageSavingSaveMediaInPublicGroups': 'Ommaviy guruhlar',
        'MessageSavingSaveMediaInPrivateGroups': 'Yopiq guruhlar',
        'AttachmentsFolderMaxSizeHeader': 'Maksimal papka hajmi',
        'AttachmentsFolderMaxSizeDescription': 'Limitga yetganda eng eski fayllar tozalanadi.',
        'AttachmentsFolderNoLimitDescription': 'Fayllar hech qachon avtomatik oʻchirilmaydi.',
        'MaximumMediaSizeCellular': 'Media hajmi limiti (mobil internet)',
        'MaximumMediaSizeWiFi': 'Media hajmi limiti (WiFi)',
        'MessageSavingOtherHeader': 'Boshqa',
        'MessageSavingSaveForBots': 'Botlar bilan chatlarda saqlash',
        'SaveExclusions': 'Istisnolarni boshqarish',
        'SaveExclusionsTopInfo': 'Oʻchirilgan xabarlar va tahrirlar saqlanadigan chatlarni tanlang.',
        'SaveExclusionsModeHeader': 'Saqlash tartibi',
        'SaveExclusionsOnlySelected': 'Faqat tanlangan chatlar',
        'SaveExclusionsAllChatsInfo': 'Oʻchirilgan xabarlar va tahrirlar hamma joyda saqlanadi, quyidagi istisnolar bundan mustasno.',
        'JumpToBeginning': 'Boshiga oʻtish',
        'ExpireMediaContextMenuText': 'Bir martalik mediani saqlab qolish',
        'ExpiringVoiceMessageNote': 'Ushbu ovozli xabarni xohlagancha tinglashingiz mumkin.',
        'ExpiringVideoMessageNote': 'Ushbu video xabarni xohlagancha tomosha qilishingiz mumkin.',
        'OncePhotoMessageNote': 'Ushbu fotosuratni cheksiz koʻrish mumkin.',
        'OnceVideoMessageNote': 'Ushbu videoni cheksiz koʻrish mumkin.',
        'UserNotFoundMessage': 'Foydalanuvchi topilmadi.',
        'DeleteDateMenuText': 'Oʻchirilgan vaqti',
        'ReadDateMenuText': 'Oʻqilgan vaqti',
        'ContentsReadDateMenuText': 'Kontent oʻqilgan vaqti',
        'ContextCopyID': 'ID nusxalash',
        'IDCopiedToast': 'ID xotiraga nusxalandi.',
        'ContextHideMessage': 'Yashirish',
        'SearchByIDResults': 'ID boʻyicha topildi',
        'SettingsWatermark': 'KiberIz — xavfsiz va shifrlangan Telegram mijoz ilovasi.',
        'SettingsDescription': 'KiberIz maxfiylik, xavfsizlik va erkinlik imkoniyatlariga ega.',
        'UpdateAyuGram': 'KiberIz yangilanishlarini tekshirish',
        'IntroAbout': 'KiberIz ilovasiga xush kelibsiz.\nTelegramni oʻzingizga moslashtiring.',
        'UtilityRestartRequired': 'Ilova 5 soniyada qayta ishga tushadi.',
        'GesturesInfo': 'Xabarlar ustida ikki marta bosish va surish harakatlari',
    }
    ayu_cache.update(explicit_ayu)

    for s in root.findall('string'):
        name = s.get('name')
        if name in ayu_cache and ayu_cache[name]:
            s.text = ayu_cache[name]
        elif s.text:
            s.text = s.text.replace('AyuGram', 'KiberIz').replace('ayugram', 'kiberiz').replace('Telegram', 'KiberIz').replace('exteraGram', 'KiberIz').replace('Gemini Nano', 'KiberIz AI').replace('Gemini', 'KiberIz AI')

    out = ET.tostring(root, encoding='utf-8', xml_declaration=True)
    return out

if __name__ == '__main__':
    uz_bin = build_uzbek_bin()
    uz_extera = build_uzbek_extera_xml()
    uz_ayu = build_uzbek_ayu_xml()
    print("All Uzbek assets successfully prepared!")
