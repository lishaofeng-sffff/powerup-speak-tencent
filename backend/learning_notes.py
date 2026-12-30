"""Bilingual learning notes for PowerUp Speak (Cambridge Power Up Level 2–3).

Provides:
1. Chinese translations for all curriculum vocabulary keywords (with IPA & EN meaning).
2. Compound words, collocations, phrasal verbs, and common expressions matched per passage.
3. Sentence-level grammar explanations with simple examples (EN + 中文) for challenging structures.
"""

from __future__ import annotations

import re
from typing import Any

# Complete Chinese translations for all 168 curated keywords in curriculum.py
KEYWORD_ZH: dict[str, str] = {
    "acorn": "橡果；橡子",
    "admire": "欣赏；赞赏",
    "aeroplane": "飞机（英式拼写）",
    "album": "相册；影集",
    "amber": "琥珀色；暖金橙色",
    "ancient": "古老的；古代的",
    "apricot": "杏子",
    "aprons": "围裙",
    "arches": "呈拱形横跨",
    "assembly": "全校晨会；集会",
    "astronaut": "宇航员",
    "atlas": "地图册",
    "attract": "吸引",
    "autumn": "秋天（英式）",
    "awning": "遮阳篷",
    "bakery": "面包店",
    "balcony": "阳台",
    "baton": "接力棒",
    "bedtime": "就寝时间；睡觉时间",
    "biscuits": "饼干（英式）",
    "bounced": "弹回；迅速恢复",
    "breeze": "微风",
    "centre": "中心（英式拼写）",
    "character": "角色；人物",
    "cheeky": "调皮的；顽皮的（英式）",
    "cheerful": "快乐的；开朗的",
    "chilly": "微冷的；凉飕飕的",
    "choir": "合唱团",
    "chore": "家务活",
    "cinnamon": "肉桂",
    "citizen": "公民；市民",
    "classmate": "同班同学",
    "cliff": "悬崖；峭壁",
    "coach": "教练",
    "compass": "指南针；罗盘",
    "cosy": "温暖舒适的（英式拼写）",
    "cough": "咳嗽",
    "craters": "环形山；陨石坑",
    "crunching": "发出嘎吱声",
    "cupboard": "橱柜；碗柜",
    "cyclists": "骑自行车的人",
    "darted": "猛冲；飞快地游动",
    "dashed": "飞奔；冲向",
    "delicate": "精致的；娇嫩的",
    "digital": "数字的；电子的",
    "double-decker": "双层巴士（英式）",
    "droplets": "小水滴",
    "elderly": "年长的；上了年纪的",
    "encouraging": "鼓励的；鼓舞人心的",
    "engineer": "工程师",
    "exercising": "锻炼身体",
    "exhibition": "展览；陈列",
    "favourite": "最喜欢的（英式拼写）",
    "ferry": "渡轮",
    "flat": "公寓（英式）",
    "float": "漂浮",
    "fluffy": "毛茸茸的；蓬松的",
    "footbridge": "人行天桥",
    "gadgets": "电子小玩意；小装置",
    "garden": "花园；院子（英式）",
    "geography": "地理课；地理学",
    "geometric": "几何图形的",
    "glance": "瞥一眼；快速看一眼",
    "glasshouse": "玻璃温室",
    "glided": "平滑地滑行",
    "goggles": "泳镜；护目镜",
    "grandparents": "祖父母；外祖父母",
    "gums": "牙龈",
    "gust": "一阵强风",
    "hallway": "门厅；走廊",
    "harbour": "港口；海港",
    "headteacher": "校长（英式）",
    "heartbeat": "心跳",
    "hideout": "秘密基地；藏身处",
    "humming": "发出嗡嗡声",
    "invisible": "看不见的；无形的",
    "journey": "旅程；旅行",
    "juicy": "多汁的",
    "jumpers": "毛衣；套头衫（英式）",
    "keyring": "钥匙扣；钥匙圈",
    "lanterns": "灯笼",
    "lighthouse": "灯塔",
    "magnet": "磁铁",
    "marmalade": "橘子果酱（英式）",
    "mate": "伙伴；朋友（英式）",
    "materials": "材料；材质",
    "meadow": "草地；牧场",
    "memories": "回忆；记忆",
    "minty": "薄荷味的",
    "mossy": "长满青苔的",
    "neat": "整洁的；工整的",
    "nectar": "花蜜",
    "neighbourhood": "街区；社区（英式拼写）",
    "nervous": "紧张的；不安的",
    "opposite": "在……对面",
    "pancakes": "煎饼；薄饼",
    "passenger": "乘客",
    "passports": "护照",
    "password": "密码",
    "patiently": "耐心地",
    "pavement": "人行道（英式）",
    "peaceful": "宁静的；和平的",
    "peeking": "探出头看；偷看",
    "petrol": "汽油（英式）",
    "picnic": "野餐",
    "pitching": "搭（帐篷）",
    "playtime": "课间休息时间（英式）",
    "plenty": "大量的；充足的",
    "politely": "有礼貌地",
    "postcards": "明信片",
    "poster": "海报",
    "practise": "练习（英式动词拼写）",
    "prediction": "预测；猜测",
    "primary": "小学的",
    "prism": "三棱镜",
    "programmed": "编写程序；编程",
    "pupils": "小学生；学生（英式）",
    "railway": "铁路；铁道",
    "raincoats": "雨衣",
    "recycling": "回收利用",
    "refreshed": "神清气爽的；恢复精力的",
    "relay": "接力赛",
    "riddles": "谜语",
    "ripe": "成熟的",
    "roots": "树根；根部",
    "rucksack": "双肩背包（英式）",
    "scooter": "滑板车",
    "screen": "屏幕",
    "sensors": "传感器",
    "shower": "阵雨",
    "signpost": "路标；指示牌",
    "skeleton": "骨骼；骨架",
    "slipped": "滑落；滑倒",
    "solar": "太阳能的；太阳的",
    "sprinkled": "撒上；洒下",
    "square": "广场",
    "squirrel": "松鼠",
    "stalls": "摊位；货摊",
    "steered": "转向；驾驶",
    "strangers": "陌生人",
    "stretch": "伸展；拉伸",
    "stroll": "散步；漫步",
    "suitcases": "行李箱",
    "sunlight": "阳光",
    "sunset": "日落；傍晚",
    "tablet": "平板电脑",
    "tangerine": "橘红色的；柑橘色",
    "telescope": "望远镜",
    "temperature": "体温；发烧",
    "term": "学期（英式）",
    "thoughtful": "体贴的；周到的",
    "timetable": "课程表（英式）",
    "tin": "铁盒；罐头盒",
    "torch": "手电筒（英式）",
    "towels": "毛巾",
    "uncovered": "发掘出；揭开",
    "underground": "地铁（英式）",
    "upbeat": "轻快欢快的",
    "usually": "通常；经常",
    "velvety": "丝滑绵密的",
    "vivid": "鲜艳的；生动的",
    "warmly": "热情地；温暖地",
    "waterfall": "瀑布",
    "weave": "编织",
    "whisper": "轻声说；耳语",
    "winding": "蜿蜒曲折的",
    "windowsill": "窗台",
    "wobbled": "摇晃；站不稳",
}


# Curated compound words, collocations, phrasal verbs & common expressions
# Ordered by preference; matched longest-first per sentence without overlapping.
PHRASES_CATALOG: list[dict[str, str]] = [
    # Travel & Holidays
    {"text": "took an early train", "type": "phrase", "en": "caught a train early in the morning", "zh": "坐早班火车"},
    {"text": "seaside town", "type": "compound", "en": "a town located right by the sea", "zh": "海滨小镇"},
    {"text": "railway map", "type": "compound", "en": "a map showing train lines and stations", "zh": "铁路路线图"},
    {"text": "goes straight to", "type": "phrase", "en": "travels directly to a place without stopping", "zh": "直达……"},
    {"text": "turned left", "type": "phrase", "en": "changed direction to the left side", "zh": "向左转"},
    {"text": "turn right", "type": "phrase", "en": "change direction to the right side", "zh": "向右转"},
    {"text": "rowing boats", "type": "compound", "en": "small boats moved using wooden oars", "zh": "划艇；小木船"},
    {"text": "top deck", "type": "compound", "en": "the upper open or seating level of a boat or bus", "zh": "上层甲板 / 巴士二层"},
    {"text": "lots of", "type": "phrase", "en": "a large number or amount of something", "zh": "许多；大量"},
    {"text": "double-decker bus", "type": "compound", "en": "a classic British bus with two floors", "zh": "双层巴士"},
    {"text": "clock tower", "type": "compound", "en": "a tall tower with a large clock on top", "zh": "钟楼"},
    {"text": "couldn't stop smiling", "type": "phrase", "en": "kept smiling because you felt so happy", "zh": "忍不住一直笑"},
    {"text": "wrap up", "type": "phrase", "en": "put on warm clothes or blankets to stay cosy", "zh": "穿暖和；裹紧"},
    {"text": "sleeping bags", "type": "compound", "en": "warm padded bags for sleeping in a tent", "zh": "睡袋"},
    {"text": "along the way", "type": "phrase", "en": "during the journey from one place to another", "zh": "一路上；沿途"},
    # Family & Home
    {"text": "sets the table", "type": "phrase", "en": "places plates, cups, and cutlery before a meal", "zh": "摆好餐具"},
    {"text": "even though", "type": "phrase", "en": "despite the fact that; although", "zh": "即使；虽然"},
    {"text": "board game", "type": "compound", "en": "a tabletop game played with pieces on a board", "zh": "桌游；棋盘游戏"},
    {"text": "living room", "type": "compound", "en": "the main room in a home for relaxing together", "zh": "客厅"},
    {"text": "as a team", "type": "phrase", "en": "working together with others towards one goal", "zh": "作为一个团队；齐心协力"},
    {"text": "come from", "type": "phrase", "en": "be born in or belong to a place or family", "zh": "来自；出身于"},
    {"text": "back garden", "type": "compound", "en": "the grassy yard behind a British house", "zh": "后花园；后院"},
    {"text": "plant pots", "type": "compound", "en": "containers used for growing flowers or herbs", "zh": "花盆"},
    {"text": "surprise party", "type": "compound", "en": "a secret celebration planned for someone", "zh": "惊喜派对"},
    {"text": "sponge cake", "type": "compound", "en": "a light, soft, airy baked cake", "zh": "海绵蛋糕"},
    {"text": "wakes up", "type": "phrase", "en": "stops sleeping and opens one's eyes", "zh": "醒来"},
    # School & Learning
    {"text": "half past eight", "type": "phrase", "en": "8:30 (thirty minutes after eight o'clock)", "zh": "八点半"},
    {"text": "take a deep breath", "type": "phrase", "en": "breathe in lots of air slowly to feel calm or ready", "zh": "深吸一口气"},
    {"text": "in harmony", "type": "phrase", "en": "singing or playing musical notes that blend nicely", "zh": "和谐地；合声地"},
    {"text": "folk song", "type": "compound", "en": "a traditional song passed down in a country", "zh": "民歌"},
    {"text": "stand tall", "type": "phrase", "en": "stand up straight with confidence", "zh": "挺直身子站好"},
    {"text": "gives me goosebumps", "type": "phrase", "en": "makes you feel thrilled or deeply moved", "zh": "让我起鸡皮疙瘩（非常激动）"},
    {"text": "primary school", "type": "compound", "en": "school for children aged 5 to 11 in the UK", "zh": "小学"},
    {"text": "relay race", "type": "compound", "en": "a team running race where runners pass a baton", "zh": "接力赛跑"},
    {"text": "as fast as I could", "type": "phrase", "en": "at my very highest possible speed", "zh": "尽我所能跑得最快"},
    {"text": "came second", "type": "phrase", "en": "finished in second place in a race or game", "zh": "获得第二名"},
    {"text": "proud of", "type": "phrase", "en": "feeling very pleased about an achievement", "zh": "为……感到自豪"},
    {"text": "school library", "type": "compound", "en": "a quiet room at school filled with books to borrow", "zh": "学校图书馆"},
    {"text": "stronger and stronger", "type": "phrase", "en": "becoming more and more strong over time", "zh": "越来越强"},
    {"text": "classroom wall", "type": "compound", "en": "the wall inside a classroom where work is displayed", "zh": "教室墙壁"},
    {"text": "mini museum", "type": "compound", "en": "a small classroom display showing interesting objects", "zh": "迷你博物馆"},
    {"text": "wax tablets", "type": "compound", "en": "flat wooden boards covered in wax used for writing long ago", "zh": "蜡板（古代书写板）"},
    {"text": "drawing app", "type": "compound", "en": "a software programme for sketching pictures on a tablet", "zh": "绘画应用"},
    {"text": "digital pen", "type": "compound", "en": "an electronic stylus used to draw on a screen", "zh": "数码笔；手写笔"},
    {"text": "in minutes", "type": "phrase", "en": "very quickly, within just a few minutes", "zh": "几分钟之内"},
    # Science
    {"text": "science lab", "type": "compound", "en": "a special room for doing science experiments", "zh": "科学实验室"},
    {"text": "wrote down", "type": "phrase", "en": "recorded words or ideas on paper", "zh": "写下来；记录下来"},
    {"text": "each other", "type": "phrase", "en": "one another (between two or more things)", "zh": "互相；彼此"},
    {"text": "set up", "type": "phrase", "en": "put equipment in place so it is ready to use", "zh": "架设；搭建；准备好"},
    {"text": "solar system", "type": "compound", "en": "the Sun and all the planets orbiting around it", "zh": "太阳系"},
    {"text": "one day", "type": "phrase", "en": "at some time in the future", "zh": "总有一天；将来某天"},
    {"text": "again and again", "type": "phrase", "en": "happening repeatedly many times", "zh": "一次又一次；反复地"},
    {"text": "made of", "type": "phrase", "en": "formed or built using a certain material or parts", "zh": "由……组成 / 制成"},
    {"text": "splash of water", "type": "phrase", "en": "a small amount of water poured gently", "zh": "一点点水"},
    # Technology
    {"text": "coding club", "type": "compound", "en": "an after-school group for learning programming", "zh": "编程社团"},
    {"text": "in the future", "type": "phrase", "en": "in the years that are still to come", "zh": "在未来；将来"},
    {"text": "straight away", "type": "phrase", "en": "immediately, without waiting (British English)", "zh": "立刻；马上"},
    {"text": "solar panels", "type": "compound", "en": "flat dark boards that turn sunlight into electricity", "zh": "太阳能电池板"},
    {"text": "instead of", "type": "phrase", "en": "in place of something else", "zh": "代替；而不是"},
    {"text": "grow up", "type": "phrase", "en": "become an adult as you get older", "zh": "长大"},
    {"text": "eco-friendly", "type": "compound", "en": "designed not to harm the natural environment", "zh": "环保的；生态友好的"},
    {"text": "video call", "type": "compound", "en": "a phone call where you can see each other on screen", "zh": "视频通话"},
    {"text": "far away", "type": "phrase", "en": "at a long distance from here", "zh": "遥远地；在远处"},
    {"text": "hold up", "type": "phrase", "en": "lift something higher so someone can see it", "zh": "举起来"},
    {"text": "no matter how", "type": "phrase", "en": "regardless of how much or in what way", "zh": "无论多么……"},
    {"text": "3D printer", "type": "compound", "en": "a machine that builds solid objects layer by layer", "zh": "3D打印机"},
    {"text": "layer by tiny layer", "type": "phrase", "en": "one very thin level added on top of another", "zh": "一层又一层地"},
    # Friends
    {"text": "at break time", "type": "phrase", "en": "during the short rest between school lessons (UK)", "zh": "在课间休息时"},
    {"text": "table tennis", "type": "compound", "en": "a fast indoor game played with bats on a table", "zh": "乒乓球"},
    {"text": "home time", "type": "compound", "en": "the end of the school day when children go home", "zh": "放学时间"},
    {"text": "blanket fort", "type": "compound", "en": "a cosy play tent made from blankets and chairs", "zh": "毛毯堡垒"},
    {"text": "comic books", "type": "compound", "en": "books telling stories through colourful drawings", "zh": "漫画书"},
    {"text": "slipped off", "type": "phrase", "en": "came loose and fell off its place", "zh": "滑落；脱落"},
    {"text": "roller skating", "type": "compound", "en": "gliding along on boots with wheels underneath", "zh": "滑旱冰；轮滑"},
    {"text": "at first", "type": "phrase", "en": "in the beginning, before things changed", "zh": "起初；一开始"},
    {"text": "cheered me on", "type": "phrase", "en": "shouted encouraging words to support me", "zh": "为我加油鼓劲"},
    {"text": "all the way", "type": "phrase", "en": "for the entire distance without stopping", "zh": "一路；一直到"},
    {"text": "brand new", "type": "phrase", "en": "completely new, as if never used before", "zh": "全新的"},
    {"text": "look out for", "type": "phrase", "en": "take care of and protect someone", "zh": "照看；关心彼此"},
    {"text": "in a flash", "type": "phrase", "en": "very quickly, in almost no time", "zh": "一瞬间；眨眼之间"},
    {"text": "friendship bracelets", "type": "compound", "en": "woven colourful bands given to close friends", "zh": "友谊手链"},
    # Nature
    {"text": "fresh air", "type": "phrase", "en": "clean, cool outdoor air", "zh": "新鲜空气"},
    {"text": "peeking out", "type": "phrase", "en": "appearing slightly from behind clouds or cover", "zh": "探出头来；露出来"},
    {"text": "from petal to petal", "type": "phrase", "en": "moving gently from one flower petal to the next", "zh": "在花瓣之间穿梭"},
    {"text": "nature walk", "type": "compound", "en": "a walk outdoors to observe plants and wildlife", "zh": "自然徒步；郊游"},
    {"text": "crystal-clear", "type": "compound", "en": "so clean and clear that you can see right through it", "zh": "清澈见底的"},
    {"text": "take time to", "type": "phrase", "en": "spend unhurried time doing something worthwhile", "zh": "花时间去……"},
    {"text": "maple trees", "type": "compound", "en": "trees whose leaves turn bright orange and red in autumn", "zh": "枫树"},
    # Food
    {"text": "fruit salad", "type": "compound", "en": "a bowl of different fresh chopped fruits mixed together", "zh": "水果沙拉"},
    {"text": "paper bag", "type": "compound", "en": "a light bag made of paper for carrying bakery food", "zh": "纸袋"},
    {"text": "wooden board", "type": "compound", "en": "a flat piece of wood used for chopping food", "zh": "木菜板"},
    {"text": "farmers' market", "type": "compound", "en": "an outdoor market where local farmers sell fresh produce", "zh": "农夫集市"},
    {"text": "put on", "type": "phrase", "en": "place clothes or an apron onto your body", "zh": "穿上；戴上"},
    {"text": "a pinch of", "type": "phrase", "en": "a very small amount held between thumb and finger", "zh": "一小撮；少许"},
    {"text": "mixing bowl", "type": "compound", "en": "a large deep bowl for stirring ingredients together", "zh": "搅拌碗；料理盆"},
    # Health
    {"text": "plenty of", "type": "phrase", "en": "more than enough of something good", "zh": "充足的；大量的"},
    {"text": "stay up", "type": "phrase", "en": "remain awake past your usual bedtime", "zh": "熬夜；不睡觉"},
    {"text": "a good night's sleep", "type": "phrase", "en": "a full, restful night of deep sleep", "zh": "睡个好觉"},
    {"text": "swimming pool", "type": "compound", "en": "a large water-filled pool built for swimming", "zh": "游泳池"},
    {"text": "woke up", "type": "phrase", "en": "past tense of wake up; stopped sleeping", "zh": "醒来（过去式）"},
    {"text": "stayed at home", "type": "phrase", "en": "remained indoors at home instead of going out", "zh": "待在家里"},
    {"text": "bounced right back", "type": "phrase", "en": "recovered energy and health very quickly", "zh": "很快恢复活力"},
    {"text": "brush our teeth", "type": "phrase", "en": "clean our teeth with a toothbrush and toothpaste", "zh": "刷牙"},
    {"text": "taking care of", "type": "phrase", "en": "looking after and keeping something healthy", "zh": "照顾；爱护"},
    {"text": "sit up straight", "type": "phrase", "en": "sit with a tall, upright back", "zh": "坐直"},
    {"text": "breathe in", "type": "phrase", "en": "pull air slowly into your lungs", "zh": "吸气"},
    {"text": "breathe out", "type": "phrase", "en": "let air flow gently out of your lungs", "zh": "呼气"},
    {"text": "slows down", "type": "phrase", "en": "becomes slower and calmer", "zh": "慢下来；放缓"},
    {"text": "looking after", "type": "phrase", "en": "caring for someone or something (British English)", "zh": "照顾；照料"},
    # City
    {"text": "excuse me", "type": "phrase", "en": "a polite phrase to get someone's attention", "zh": "打扰一下；请问"},
    {"text": "town square", "type": "compound", "en": "an open public plaza in the middle of a town", "zh": "城镇广场"},
    {"text": "go straight past", "type": "phrase", "en": "walk forward without turning until you pass a landmark", "zh": "直走经过……"},
    {"text": "city centre", "type": "compound", "en": "the busy central area of a city (British spelling)", "zh": "市中心"},
    {"text": "as soon as", "type": "phrase", "en": "at the very moment something happens", "zh": "一……就……"},
    {"text": "gift shop", "type": "compound", "en": "a shop selling souvenirs and small presents", "zh": "礼品店；纪念品店"},
    {"text": "high street", "type": "compound", "en": "the main shopping street of a British town", "zh": "主商业街（英式）"},
    {"text": "underground train", "type": "compound", "en": "a train that runs in tunnels beneath a city (UK)", "zh": "地铁列车"},
    {"text": "botanical garden", "type": "compound", "en": "a public garden growing plants from around the world", "zh": "植物园"},
    {"text": "all year round", "type": "phrase", "en": "during every season of the entire year", "zh": "一年到头；全年"},
    {"text": "bike lanes", "type": "compound", "en": "marked road paths just for cyclists", "zh": "自行车道"},
    {"text": "on foot", "type": "phrase", "en": "walking rather than riding a bus or car", "zh": "步行"},
    {"text": "zebra crossing", "type": "compound", "en": "black-and-white stripes on a road where pedestrians cross", "zh": "斑马线"},
]


def _parse_keyword_entry(raw_tip: str, word: str) -> dict[str, str]:
    """Split '/IPA/ — English definition' into structured {ipa, en, zh}."""
    ipa = ""
    en = raw_tip.strip()
    if "—" in raw_tip:
        parts = raw_tip.split("—", 1)
        ipa = parts[0].strip()
        en = parts[1].strip()
    zh = KEYWORD_ZH.get(word.lower(), "")
    return {"ipa": ipa, "en": en, "zh": zh}


def build_vocab_map(keywords: dict[str, str]) -> dict[str, dict[str, str]]:
    """Convert raw keywords dict into bilingual structured vocab entries."""
    result: dict[str, dict[str, str]] = {}
    for word, tip in (keywords or {}).items():
        result[word] = _parse_keyword_entry(tip, word)
    return result


def match_phrases_for_sentences(sentences: list[str]) -> list[dict[str, str]]:
    """Return unique curated phrases/compound words that appear in the given sentences."""
    full_lower = " ".join(sentences).lower()
    matched: list[dict[str, str]] = []
    seen_texts: set[str] = set()

    # Sort longest first so longer expressions win over shorter substrings
    for item in sorted(PHRASES_CATALOG, key=lambda x: len(x["text"]), reverse=True):
        phrase = item["text"].lower()
        if phrase in seen_texts:
            continue
        pattern = r"(?<![a-z0-9'])" + re.escape(phrase) + r"(?![a-z0-9'])"
        if re.search(pattern, full_lower):
            seen_texts.add(phrase)
            matched.append(dict(item))
    return matched


# Grammar rules ordered from most specific / challenging to broader Level 2–3 targets.
# Each tuple: (compiled_regex, note_dict)
_GRAMMAR_RULES: list[tuple[re.Pattern[str], dict[str, str]]] = [
    (
        re.compile(r"\b(?:was|were)\s+[a-z]+ing\b.*\bwhen\b|\bwhen\b.*\b(?:was|were)\s+[a-z]+ing\b", re.I),
        {
            "point": "Past Continuous + When",
            "point_zh": "过去进行时 + when",
            "explain_en": "Use 'was/were + verb-ing' for a longer action in progress, and 'when + Past Simple' for the action that suddenly happened.",
            "explain_zh": "用 was/were + 动词-ing 表示当时正在进行的背景动作，when 引导一般过去时表示突然发生的新动作。",
            "example": "I was reading a book when the phone rang.",
            "example_zh": "电话响的时候，我正在看书。",
        },
    ),
    (
        re.compile(r"\bhad\s+already\s+[a-z]+(?:ed|en|de|ne|wn|gt|ht|pt)\b", re.I),
        {
            "point": "Past Perfect (had + past participle)",
            "point_zh": "过去完成时（过去的过去）",
            "explain_en": "Use 'had + past participle' to show an action finished even earlier than another moment in the past.",
            "explain_zh": "用 had + 过去分词表示在过去某一时刻之前就已经完成的动作。",
            "example": "She had already packed her bag before the bus arrived.",
            "example_zh": "在公交车到来之前，她就已经收拾好书包了。",
        },
    ),
    (
        re.compile(r"\beven\s+though\b", re.I),
        {
            "point": "Even though (Concession)",
            "point_zh": "让步状语从句（even though 即使）",
            "explain_en": "Use 'even though' to introduce a surprising contrast between two true facts.",
            "explain_zh": "用 even though 引导让步状语从句，表示“即使 / 虽然……，但是……”，注意后面不再加 but。",
            "example": "Even though it rained, we still enjoyed our picnic.",
            "example_zh": "即使下雨了，我们依然享受了这次野餐。",
        },
    ),
    (
        re.compile(r"\bno\s+matter\s+(?:how|what|where|when)\b", re.I),
        {
            "point": "No matter how / what",
            "point_zh": "让步结构（无论多么……）",
            "explain_en": "Use 'no matter how + adjective/adverb' to say the result stays the same in every situation.",
            "explain_zh": "用 no matter how 表示“无论多么……”，说明在任何情况下结果都不会改变。",
            "example": "No matter how busy I am, I always read before bed.",
            "example_zh": "无论我有多忙，睡前我都会看书。",
        },
    ),
    (
        re.compile(r"\bas\s+soon\s+as\b", re.I),
        {
            "point": "As soon as (Time Clause)",
            "point_zh": "时间状语从句（as soon as 一……就……）",
            "explain_en": "Use 'as soon as' to show that the second action happened immediately after the first one.",
            "explain_zh": "用 as soon as 连接两个紧接着发生的动作，表示“一……就……”。",
            "example": "As soon as we opened the door, our puppy ran to greet us.",
            "example_zh": "我们一打开门，小狗就跑过来迎接我们。",
        },
    ),
    (
        re.compile(r"\bwhenever\b", re.I),
        {
            "point": "Whenever (Every time that)",
            "point_zh": "时间状语从句（whenever 每当……）",
            "explain_en": "'Whenever' means 'every time that' and connects a trigger situation with what you always do.",
            "explain_zh": "whenever 意为“每当……的时候”，用来描述每逢某种情况就会发生的习惯动作。",
            "example": "Whenever I hear that song, I feel happy.",
            "example_zh": "每当我听到那首歌，我就感到很开心。",
        },
    ),
    (
        re.compile(r"\b(?:is|are|was|were)\s+(?:actually\s+)?made\s+of\b|\bto\s+be\s+[a-z]+ed\b", re.I),
        {
            "point": "Passive Structure (be made of / to be + done)",
            "point_zh": "被动表达（由……制成 / 等待被……）",
            "explain_en": "Use 'be + past participle' when the focus is on what happens to the object rather than who does it.",
            "explain_zh": "用 be + 过去分词强调事物本身的状态或“被……”的动作，而不是执行者。",
            "example": "This warm scarf is made of soft wool.",
            "example_zh": "这条暖和的围巾是由柔软的羊毛制成的。",
        },
    ),
    (
        re.compile(r"\b(?:as\s+[a-z]+\s+as\s+(?:I\s+could|exercising|possible|a\s+[a-z]+))\b", re.I),
        {
            "point": "As ... as (Equal Comparison)",
            "point_zh": "同级比较（as + 形容词/副词原级 + as）",
            "explain_en": "Use 'as + adjective/adverb + as' to compare two things equally, or 'as ... as I could' to mean 'to the utmost'.",
            "explain_zh": "用 as + 原级 + as 表示“和……一样……”；as ... as I could 表示“尽可能……”。",
            "example": "Reading is just as fun as playing a game.",
            "example_zh": "阅读和玩游戏一样有趣。",
        },
    ),
    (
        re.compile(r"\b(?:am|is|are)\s+going\s+to\s+[a-z]+\b", re.I),
        {
            "point": "Be going to (Future Plans)",
            "point_zh": "一般将来时（be going to 打算/计划）",
            "explain_en": "Use 'am/is/are + going to + base verb' to talk about a plan you have already decided for the future.",
            "explain_zh": "用 am/is/are + going to + 动词原形表示已经决定好的未来计划或打算。",
            "example": "We are going to visit the science museum this Sunday.",
            "example_zh": "这个周日我们打算去参观科学博物馆。",
        },
    ),
    (
        re.compile(r"\bwould\s+like(?:\s+to\s+[a-z]+|\s+(?:one|two|a|some))\b", re.I),
        {
            "point": "Would like (Polite Wish / Order)",
            "point_zh": "礼貌表达愿望或点单（would like）",
            "explain_en": "'Would like (to)' is a polite, friendly way to say 'want (to)' in British English.",
            "explain_zh": "would like (to) 是英式英语中表达“想要……”最礼貌、自然的方式，比 want 更客气。",
            "example": "I would like to try the orange juice, please.",
            "example_zh": "请问我想要一杯橙汁。",
        },
    ),
    (
        re.compile(r"\bcould\s+you\s+tell\s+me\b|\bcould(?:n't)?\s+(?:see|stop|introduce|hear)\b", re.I),
        {
            "point": "Could / Couldn't",
            "point_zh": "情态动词 could / couldn't",
            "explain_en": "Use 'could/couldn't + base verb' for past ability, or 'Could you...?' to ask politely for help.",
            "explain_zh": "could / couldn't 后接动词原形，既可表示过去“能 / 不能”，也可用于礼貌请求（Could you...?）。",
            "example": "From the hill, we could see the whole bay.",
            "example_zh": "从山坡上，我们能看到整个海湾。",
        },
    ),
    (
        re.compile(r"\b(?:has|have)\s+to\s+[a-z]+\b", re.I),
        {
            "point": "Have to / Has to (Obligation)",
            "point_zh": "情态表达（have to / has to 必须；不得不）",
            "explain_en": "Use 'have to' (or 'has to' for he/she/everyone) + base verb for rules or jobs you need to do.",
            "explain_zh": "用 have to / has to + 动词原形表示“必须、需要做某事”；主语是第三人称单数或 everyone 时用 has to。",
            "example": "Everyone has to wear a seatbelt in the car.",
            "example_zh": "坐车时每个人都必须系好安全带。",
        },
    ),
    (
        re.compile(r"\bshould(?:n't)?\s+[a-z]+\b", re.I),
        {
            "point": "Should / Shouldn't (Advice)",
            "point_zh": "情态动词 should / shouldn't（建议）",
            "explain_en": "Use 'should + base verb' to give helpful advice, and 'shouldn't' for things that are not a good idea.",
            "explain_zh": "should / shouldn't + 动词原形用来给出善意建议，表示“应该 / 不应该……”。",
            "example": "You should drink warm water when you have a cough.",
            "example_zh": "咳嗽的时候你应该多喝温水。",
        },
    ),
    (
        re.compile(r"\bmust(?:n't)?\s+[a-z]+\b", re.I),
        {
            "point": "Must / Mustn't (Strong Rules)",
            "point_zh": "情态动词 must / mustn't（规则与禁止）",
            "explain_en": "Use 'must + base verb' for important rules you have to follow, without adding 'to' before the verb.",
            "explain_zh": "must 后直接接动词原形（不加 to），表示必须遵守的重要规则。",
            "example": "We must keep quiet inside the library.",
            "example_zh": "我们在图书馆里必须保持安静。",
        },
    ),
    (
        re.compile(r"\b(?:the\s+most\s+[a-z]+|the\s+(?:largest|best|brightest|fastest|biggest))\b", re.I),
        {
            "point": "Superlatives (the -est / the most ...)",
            "point_zh": "形容词最高级（最……）",
            "explain_en": "Use 'the + -est' for short adjectives (largest) and 'the most + adjective' for longer ones (the most exciting).",
            "explain_zh": "短形容词加 -est（如 the largest），长形容词前加 the most（如 the most exciting），表示三者及以上中的“最……”。",
            "example": "Mount Everest is the highest mountain in the world.",
            "example_zh": "珠穆朗玛峰是世界上最高的山峰。",
        },
    ),
    (
        re.compile(r"\b(?:more\s+[a-z]+\s+than|[a-z]+er\s+(?:and\s+[a-z]+er\s+)?than)\b", re.I),
        {
            "point": "Comparatives (-er than / more ... than)",
            "point_zh": "形容词比较级（比……更……）",
            "explain_en": "Compare two things using 'adjective + -er + than' (bigger than) or 'more + long adjective + than' (more exciting than).",
            "explain_zh": "两者比较时，短形容词用 -er + than（bigger than），长形容词用 more + 原级 + than（more exciting than）。",
            "example": "A train is faster than a bicycle.",
            "example_zh": "火车比自行车更快。",
        },
    ),
    (
        re.compile(r",\s*where\s+[a-z]+|\b(?:who|which|that)\s+(?:always\s+)?(?:held|rode|listens|stands|invents|showed|push|grows)\b", re.I),
        {
            "point": "Relative Clauses (who / which / that / where)",
            "point_zh": "定语从句（who / which / that / where）",
            "explain_en": "Use 'who' for people, 'which/that' for things, and 'where' for places to add extra detail about a noun.",
            "explain_zh": "用 who 指代人、which/that 指代物、where 指代地点，把补充说明自然地连在名词后面。",
            "example": "She is a friend who always helps me.",
            "example_zh": "她是一位总是帮助我的朋友。",
        },
    ),
    (
        re.compile(r"\b(?:if|when)\s+you\s+[a-z]+.*,\s*(?:they|you|it)\b|\bwhen\s+the\s+warm\s+sun\s+heats\b", re.I),
        {
            "point": "Zero Conditional (When / If + Present Simple)",
            "point_zh": "零条件句（客观规律与科学事实）",
            "explain_en": "Use Present Simple in both halves ('When/If + present, ... + present') to state scientific facts that are always true.",
            "explain_zh": "前后两句都用一般现在时，表示客观规律、自然现象或必然发生的结果。",
            "example": "When you heat ice, it melts into water.",
            "example_zh": "当你加热冰块时，它会融化成水。",
        },
    ),
    (
        re.compile(r"^[A-Z][a-z]+ing\s+[a-z].*\b(?:is|makes|helps|gives|keeps|felt|leaves)\b"),
        {
            "point": "Gerund (-ing) as Subject",
            "point_zh": "动名词（V-ing）作主语",
            "explain_en": "Start a sentence with 'verb + -ing' to talk about an activity as a noun; it always takes a singular verb (is / makes / helps).",
            "explain_zh": "动词加 -ing 放在句首表示“做某事这件事”，作主语时后面的谓语动词用第三人称单数（如 is / makes / helps）。",
            "example": "Swimming every week keeps my body strong.",
            "example_zh": "每周游泳让我的身体保持强壮。",
        },
    ),
    (
        re.compile(r"\b(?:wasn't|isn't|aren't)\s+any\b", re.I),
        {
            "point": "Some vs. Any",
            "point_zh": "some 与 any 的用法区别",
            "explain_en": "Use 'some' in positive sentences, and switch to 'any' in negative sentences (wasn't any) and most questions.",
            "explain_zh": "肯定句中通常用 some（一些），在否定句（如 wasn't any）和疑问句中要换成 any。",
            "example": "We have some apples, but we don't have any pears.",
            "example_zh": "我们有一些苹果，但没有梨。",
        },
    ),
    (
        re.compile(r"\b(?:is|are)\s+[a-z]+ing\b.*\bwhile\b", re.I),
        {
            "point": "Present Continuous + While",
            "point_zh": "现在进行时 + while（同时进行）",
            "explain_en": "Use 'while' to connect two actions happening at the exact same moment.",
            "explain_zh": "用 while（当……的同时）把同一时间正在发生的两件事自然连接在一起。",
            "example": "Dad is cooking dinner while I am setting the table.",
            "example_zh": "爸爸在做晚饭的时候，我正在摆餐具。",
        },
    ),
    (
        re.compile(r"\b([a-z]+er)\s+and\s+\1\b", re.I),
        {
            "point": "Comparative + and + Comparative",
            "point_zh": "越来越……（比较级 + and + 比较级）",
            "explain_en": "Repeat a comparative adjective with 'and' (like 'stronger and stronger') to show something is changing steadily over time.",
            "explain_zh": "用“比较级 + and + 比较级”（如 stronger and stronger）表示程度随时间“越来越……”。",
            "example": "The days are getting warmer and warmer in spring.",
            "example_zh": "春天的日子变得越来越暖和了。",
        },
    ),
    (
        re.compile(r"\b(?:taught|explained|showed)\s+(?:us\s+)?how\s+[a-z]+\b", re.I),
        {
            "point": "Verb + how-clause (Indirect Question)",
            "point_zh": "宾语从句（how 引导方式或过程）",
            "explain_en": "After verbs like 'taught', 'showed', or 'explained', use 'how + subject + verb' in normal statement word order.",
            "explain_zh": "在 taught / showed / explained 后面用 how + 主语 + 动词，保持陈述句语序，表示“如何……”。",
            "example": "Our teacher showed us how plants drink water.",
            "example_zh": "老师向我们展示了植物是如何吸收水分的。",
        },
    ),
    (
        re.compile(r"\bwill\s+[a-z]+\b", re.I),
        {
            "point": "Future with Will",
            "point_zh": "一般将来时（will + 动词原形）",
            "explain_en": "Use 'will + base verb' to make predictions about the future or talk about what happens next.",
            "explain_zh": "用 will + 动词原形表示对未来的预测，或接下来将要发生的事情。",
            "example": "Tomorrow it will be sunny and warm.",
            "example_zh": "明天将会是晴朗温暖的天气。",
        },
    ),
]


def extract_grammar_notes(sentences: list[str]) -> list[dict[str, Any]]:
    """Identify notable grammar points per sentence (at most 1 note per sentence, deduplicated per passage)."""
    notes: list[dict[str, Any]] = []
    used_points: set[str] = set()

    for s_idx, sentence in enumerate(sentences):
        for pattern, rule in _GRAMMAR_RULES:
            if rule["point"] in used_points:
                continue
            if pattern.search(sentence):
                used_points.add(rule["point"])
                notes.append({"sentence_index": s_idx, **rule})
                break

    return notes
