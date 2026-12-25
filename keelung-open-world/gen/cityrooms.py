# executed inside landmarks.py: unnamed blocks downtown that get an invented shop inside, so there is more to walk into. The outline and height class stay as mapped.
FIT.update({
 'bankhall': [('one', 'reception', .5, .30, PI_ / 2), ('wall', 'atm', 'w', 1.3), ('grid', 'sofa', 4.5, 4, -PI_ / 2), ('wall', 'plant', 'e', 5)], 'vault': [('one', 'gold', .5, .5, 0), ('wall', 'safe', 'nsew', 1.6), ('grid', 'cash', 3.4, 3.4, 0)],
 'club': [('one', 'djbooth', .10, .5, 0), ('wall', 'bar', 'n', 4.4, 1.2), ('wall', 'sofa', 's', 2.4), ('grid', 'barstool', 4, 3, 0), ('wall', 'neon', 'ns', 6, .02)], 'vip': [('wall', 'sofa', 'nw', 2.4), ('grid', 'coffee', 4, 3.2, 0), ('one', 'pool', .7, .5, 0), ('wall', 'neon', 's', 5, .02)],
 'motel': [('wall', 'dbed', 'n', 4.4, 1.3), ('wall', 'wardrobe', 's', 4), ('wall', 'tvwall', 's', 4.6, .02), ('one', 'sofa', .9, .6, PI_)], 'front': [('one', 'reception', .5, .24, PI_ / 2), ('wall', 'sofa', 's', 3), ('wall', 'plant', 'ew', 4), ('wall', 'picture', 'n', 5, .02)],
 'police': [('one', 'reception', .4, .24, PI_ / 2), ('grid', 'pcdesk', 3.4, 2.8, 0), ('wall', 'gunrack', 'e', 2.6, .3), ('wall', 'notice', 'n', 5, .02)], 'jailf': [('wall', 'jail', 'n', 3.2, 1.6), ('wall', 'bench', 's', 3)],
 'arcade': [('wall', 'claw', 'n', 1.25, .65), ('wall', 'arcade', 's', 1.15, .6), ('grid', 'pool', 5.4, 4.4, 0), ('wall', 'claw', 'e', 1.25, .65), ('wall', 'neon', 'ns', 6, .02)], 'ward': [('wall', 'medbed', 'ns', 2.8, 1.1), ('one', 'instr', .5, .5, 0)],
 'gunshop': [('wall', 'gunrack', 'nw', 2.6, .3), ('grid', 'guncase', 4.2, 3.4, 0), ('wall', 'ammo', 'e', 1.7), ('one', 'cashier', .8, .75, PI_)], 'konbini': [('grid', 'gondola', 2.4, 3.2, 0), ('wall', 'drinks', 'n', 2.7), ('one', 'cashier', .85, .8, PI_), ('wall', 'atm', 'w', 6), ('wall', 'coffee', 's', 6)],
 'mod': [('wall', 'tyres', 'n', 1.7, .6), ('wall', 'workb', 's', 2.6), ('grid', 'carlift', 7.5, 6, 0), ('wall', 'toolcart', 'e', 2.4), ('wall', 'neon', 'n', 7, .02)], 'ktv': [('wall', 'sofa', 'nw', 2.2), ('grid', 'karaoke', 6, 5, 0), ('grid', 'coffee', 3, 5, 0), ('wall', 'neon', 's', 5, .02)],
 'boxing': [('one', 'ring', .5, .5, 0), ('wall', 'weights', 'n', 2.2, 1), ('wall', 'treadmill', 's', 1.4, 1.1), ('wall', 'mirror', 'e', 1.8, .02)], 'casino': [('wall', 'slot', 'ns', 1.0, .55), ('grid', 'gamble', 4.6, 4.2, 0), ('wall', 'bar', 'e', 4.4, 1.2), ('wall', 'neon', 'ns', 6, .02)],
 'seafood': [('wall', 'fishtank', 'n', 2.3), ('grid', 'table', 3.4, 3.4, 0), ('wall', 'lantern', 'ns', 4, .4), ('one', 'cashier', .9, .8, PI_)], 'wear': [('wall', 'clothes', 'nw', 1.9), ('grid', 'clothes', 3.4, 3.2, 0), ('wall', 'mirror', 's', 2.4, .02), ('one', 'cashier', .9, .8, PI_)],
 'smuggle': [('grid', 'crate', 2.4, 2.4, 0), ('wall', 'cash', 'n', 3), ('wall', 'ammo', 's', 1.9), ('wall', 'gunrack', 'e', 2.6, .3)], 'radio': [('grid', 'djbooth', 6, 5, 0), ('wall', 'server', 'n', 1.1), ('wall', 'tvwall', 's', 1.5, .02)], 'netcafe': [('grid', 'pcdesk', 2.6, 1.7, 0), ('wall', 'drinks', 'e', 2.8), ('wall', 'neon', 'n', 6, .02)]})
FIT.update({
 'bankhall': [('wall', 'teller', 'n', 2.5, .6), ('wall', 'atm', 'w', 1.4), ('one', 'rug', .3, .6, 0), ('one', 'sofa', .3, .5, PI_ / 2), ('one', 'sofa', .3, .7, -PI_ / 2), ('one', 'coffee', .3, .6, PI_ / 2), ('one', 'rug', .7, .6, 0), ('one', 'sofa', .7, .5, PI_ / 2), ('one', 'sofa', .7, .7, -PI_ / 2), ('one', 'coffee', .7, .6, PI_ / 2), ('wall', 'plant', 's', 5), ('wall', 'picture', 'e', 4, .02), ('one', 'podium', .5, .86, -PI_ / 2)],
 'vault': [('one', 'gold', .5, .5, 0), ('wall', 'safe', 'nsw', 1.6), ('grid', 'cash', 5.2, 4.6, 0)], 'vlobby': [('wall', 'safe', 'n', 1.6), ('one', 'desk', .6, .5, PI_), ('one', 'gate', .5, .3, 0), ('wall', 'cabinet', 's', 2.4), ('wall', 'tvwall', 'e', 1.6, .02)],
 'front': [('one', 'reception', .5, .16, PI_ / 2), ('one', 'rug', .24, .5, 0), ('one', 'sofa', .24, .4, PI_ / 2), ('one', 'sofa', .24, .6, -PI_ / 2), ('one', 'coffee', .24, .5, PI_ / 2), ('one', 'rug', .78, .5, 0), ('one', 'sofa', .78, .4, PI_ / 2), ('one', 'sofa', .78, .6, -PI_ / 2), ('one', 'coffee', .78, .5, PI_ / 2), ('wall', 'plant', 'ew', 4), ('wall', 'picture', 'n', 5, .02), ('one', 'sculpt', .5, .5, 0)],
 'hotelr': [('one', 'dbed', .28, .34, 0), ('one', 'wardrobe', .86, .2, PI_), ('one', 'sofa', .86, .74, PI_), ('one', 'plant', .1, .88, 0), ('one', 'lamp', .1, .1, 0), ('wall', 'tvwall', 'e', 3, .02)], 'ktvr': [('one', 'karaoke', .12, .5, 0), ('wall', 'sofa', 'e', 2.1), ('one', 'coffee', .62, .5, 0), ('wall', 'sofa', 'n', 2.2), ('wall', 'neon', 's', 5, .02)],
 'interro': [('one', 'table', .5, .5, 0), ('wall', 'mirror', 'n', 2, .02), ('one', 'lamp', .5, .5, 0)], 'evid': [('grid', 'shelf', 1.9, 3.0, 0), ('wall', 'crate', 'e', 2)], 'guard': [('grid', 'pcdesk', 3.2, 2.6, 0), ('wall', 'tvwall', 'n', 1.6, .02), ('wall', 'locker', 'e', 1.1), ('wall', 'gunrack', 'w', 2.6, .3)],
 'club': [('one', 'djbooth', .07, .5, 0), ('one', 'disco', .36, .5, 0), ('one', 'disco', .62, .5, 0), ('wall', 'bar', 'n', 4.4, 1.2), ('wall', 'sofa', 's', 2.4), ('grid', 'hightable', 4.6, 2.6, 0), ('wall', 'neon', 'ns', 6, .02)], 'vip': [('one', 'pool', .3, .5, 0), ('wall', 'bar', 's', 4.4, 1.2), ('one', 'gamble', .72, .45, 0), ('wall', 'neon', 's', 5, .02), ('one', 'disco', .5, .4, 0)], 'booth': [('wall', 'sofa', 'nw', 2.2), ('one', 'coffee', .55, .55, 0), ('wall', 'tvwall', 'e', 2.2, .02), ('one', 'plant', .9, .12, PI_), ('one', 'rug', .5, .5, 0)],
 'jailf': [('wall', 'jail', 'n', 3.15, 1.6), ('one', 'pcdesk', .2, .8, -PI_ / 2), ('one', 'pcdesk', .8, .8, -PI_ / 2), ('wall', 'notice', 's', 5, .02)],
 'arcade2': [('wall', 'claw', 'ew', 1.25, .65), ('grid', 'arcade', 1.25, 4.4, PI_ / 2), ('wall', 'arcade', 'ns', 1.15, .6), ('wall', 'neon', 'ns', 6, .02)], 'emerg': [('one', 'reception', .5, .5, PI_ / 2), ('one', 'pcdesk', .4, .5, 0), ('wall', 'medbed', 'ns', 3.0, 1.1), ('wall', 'curtain', 'ns', 3.0, 1.15), ('grid', 'instr', 6, 5, 0), ('one', 'plant', .1, .5, 0)], 'wardr': [('wall', 'medbed', 'n', 2.6, 1.1), ('one', 'instr', .5, .8, 0), ('one', 'tv', .92, .6, PI_), ('wall', 'curtain', 'n', 2.6, 1.2)], 'nurse': [('one', 'reception', .3, .5, PI_ / 2), ('one', 'reception', .7, .5, PI_ / 2), ('one', 'plant', .05, .5, 0), ('one', 'bookcart', .85, .5, 0)],
 'show': [('grid', 'turntable', 8.5, 8, 0), ('wall', 'tyres', 'n', 3.4, .6), ('wall', 'sofa', 's', 5), ('one', 'reception', .5, .5, PI_ / 2), ('wall', 'neon', 'n', 6, .02), ('wall', 'plant', 'ew', 4)], 'casino2': [('grid', 'gamble', 4.6, 4.2, 0), ('wall', 'teller', 'n', 2.5, .6), ('wall', 'bar', 'e', 4.4, 1.2), ('wall', 'neon', 's', 6, .02), ('wall', 'plant', 'w', 4)],
 'banquet': [('grid', 'roundt', 4.6, 4.4, 0), ('one', 'stage', .07, .5, 0), ('wall', 'lantern', 'ns', 4, .4), ('wall', 'picture', 'e', 4, .02)], 'kitchenr': [('wall', 'kitchen', 'ne', 2.7), ('wall', 'fridge', 's', .9), ('grid', 'workb', 3.4, 3, 0), ('wall', 'steamer', 'w', 2)], 'fitr': [('wall', 'mirror', 'ne', 2, .02), ('grid', 'curtain', 1.8, 2.2, PI_ / 2), ('one', 'lbench', .5, .85, 0)],
 'studio': [('one', 'djbooth', .3, .5, 0), ('wall', 'sofa', 'e', 2.4), ('one', 'console', .72, .5, PI_), ('one', 'rug', .5, .5, 0), ('wall', 'poster', 'n', 2.4, .02)], 'master': [('wall', 'server', 's', 1.1), ('grid', 'console', 3.4, 2.8, -PI_ / 2), ('wall', 'tvwall', 'e', 1.6, .02), ('one', 'sofa', .1, .5, 0)],
 'count': [('grid', 'cash', 3, 3, 0), ('wall', 'safe', 'n', 1.6), ('wall', 'table', 's', 3)], 'pantry': [('wall', 'drinks', 'e', 2.7), ('one', 'table', .45, .5, 0), ('wall', 'sink', 's', 2), ('one', 'fridge', .1, .1, PI_ / 2)], 'cafe': [('one', 'bar', .5, .22, PI_ / 2), ('grid', 'table', 3.2, 3, 0), ('one', 'plant', .92, .9, PI_)]})
# floors split into zones: (u0, v0, u1, v1, use, side of the door or None when open, name) in fractions of the floor; ('row', side, width, use, name) is a run of rooms along a corridor that keeps the lift free
ZONES = {
 'bankhall': [(0, 0, 1, .27, 'office', 's', '行員作業區'), (0, .27, 1, 1, 'bankhall', None, '')], 'vault': [(0, 0, .72, 1, 'vault', 'e', '金庫'), (.72, 0, 1, 1, 'vlobby', None, '')],
 'office': [(0, 0, .24, .44, 'chief', 'e', '主管辦公室'), (0, .56, .24, 1, 'meet', 'e', '會議室'), (.80, .66, 1, 1, 'pantry', 'n', '茶水間'), (.25, 0, 1, .64, 'office', None, ''), (.25, .68, .78, 1, 'office', None, '')],
 'front': [(0, 0, 1, .7, 'front', None, ''), (0, .72, .32, 1, 'meet', 'e', '會議室'), (.68, .72, 1, 1, 'cafe', 'w', '咖啡吧')], 'hotel': [('row', 'n', 5.4, 'hotelr', '客房'), ('row', 's', 5.4, 'hotelr', '客房')], 'ktv': [('row', 'n', 6.2, 'ktvr', '包廂'), ('row', 's', 6.2, 'ktvr', '包廂')],
 'vip': [(0, 0, .33, .4, 'booth', 's', '貴賓包廂#1'), (.33, 0, .66, .4, 'booth', 's', '貴賓包廂#2'), (.66, 0, 1, .4, 'booth', 's', '貴賓包廂#3'), (0, .44, 1, 1, 'vip', None, '')], 'jailf': [(0, 0, 1, .62, 'jailf', None, ''), (0, .66, .3, 1, 'interro', 'n', '偵訊室'), (.3, .66, .66, 1, 'evid', 'n', '證物室'), (.66, .66, 1, 1, 'guard', 'n', '警衛室')],
 'police': [(0, 0, .72, 1, 'police', None, ''), (.74, 0, 1, .42, 'interro', 'w', '偵訊室'), (.74, .58, 1, 1, 'guard', 'w', '值班室')], 'ward': [('row', 'n', 6.4, 'wardr', '病房'), ('row', 's', 6.4, 'wardr', '病房'), ('mid', 'nurse')], 'emerg': [(0, 0, .72, 1, 'emerg', None, ''), (.74, 0, 1, .46, 'med', 'w', '診療室'), (.74, .54, 1, 1, 'med', 'w', '檢傷室')],
 'club': [(0, 0, 1, 1, 'club', None, '')], 'seafood': [(0, 0, .72, 1, 'seafood', None, ''), (.74, 0, 1, 1, 'kitchenr', 'w', '廚房')], 'wear': [(0, 0, .7, 1, 'wear', None, ''), (.72, 0, 1, .48, 'fitr', 'w', '試衣間'), (.72, .52, 1, 1, 'fitr', 'w', '試衣間')],
 'radio': [('row', 'n', 8, 'studio', '播音室'), (0, .56, 1, 1, 'master', None, '主控室')], 'chief2': [(0, 0, .4, 1, 'chief', 'e', '老闆辦公室'), (.4, 0, .7, 1, 'count', None, '點鈔間'), (.72, 0, 1, 1, 'lounge', 'w', '休息室')] }
CITY = [ # x, z, name, wall, window, floors: (room, floor finish, kind), points of use: (floor, kind, u, v, label)
 (955, 2861, '港都商業銀行', 'granite', 'win_dark', [('營業大廳', 'marble', 'bankhall'), ('地下金庫（示意層）', 'steel_dark', 'vault'), ('行員辦公室', 'floor_carpet', 'office')], [(0, 'atm', .06, .5, '提款機'), (1, 'vault', .5, .42, '金庫：開始搬運')]),
 (839, 2956, '夜潮夜總會', 'steel_dark', 'win_curtain', [('舞池', 'floor_wood', 'club'), ('貴賓包廂', 'floor_carpet', 'vip')], [(0, 'dj', .12, .5, 'DJ 台：換音樂'), (0, 'bar', .5, .22, '吧台：喝一杯')]),
 (1133, 2757, '海韻大飯店', 'cream', 'win_curtain', [('大廳', 'marble', 'front'), ('客房 2F', 'floor_carpet', 'hotel'), ('客房 3F', 'floor_carpet', 'hotel'), ('頂樓套房', 'floor_wood', 'vip')], [(1, 'bed', .5, .3, '客房：休息'), (0, 'info', .5, .36, '櫃台：旅遊資訊')]),
 (1132, 2625, '東岸分局', 'town_white', 'win_blue', [('報案大廳', 'floor_terrazzo', 'police'), ('拘留室', 'concrete', 'jailf'), ('刑事組', 'floor_carpet', 'office')], [(0, 'police', .4, .36, '報案台：繳清罰款'), (1, 'cells', .5, .5, '拘留室')]),
 (1033, 2637, '霓虹遊藝場', 'steel_blue', 'win_curtain', [('夾娃娃機與撞球', 'floor_carpet', 'arcade'), ('大型電玩', 'floor_carpet', 'arcade2'), ('網咖', 'floor_carpet', 'netcafe')], [(0, 'claw', .5, .16, '夾娃娃機：投幣 50'), (1, 'arcade', .5, .84, '街機：打一局')]),
 (1204, 3114, '雨都綜合醫院', 'white', 'win_teal', [('急診室', 'floor_terrazzo', 'emerg'), ('病房', 'floor_terrazzo', 'ward'), ('手術與檢驗', 'wall_tile', 'med'), ('行政', 'floor_carpet', 'office')], [(0, 'med', .5, .5, '急診：治療')]),
 (1141, 3112, '老船長獵具行', 'brick_red', 'win_dark', [('賣場', 'floor_wood', 'gunshop'), ('彈藥倉', 'concrete', 'smuggle')], [(0, 'shopw', .78, .66, '老船長獵具行：買武器'), (1, 'ammo', .5, .5, '彈藥箱：補滿彈藥與護甲')]),
 (999, 3134, '雨港二十四便利店', 'town_white', 'win_teal', [('賣場', 'floor_terrazzo', 'konbini'), ('倉庫', 'concrete', 'store')], [(0, 'food', .5, .5, '便利店：買熱食'), (0, 'atm', .07, .5, '提款機')]),
 (1185, 3152, '黑潮改裝車廠', 'steel_red', 'win_dark', [('改裝車間', 'concrete', 'mod'), ('展示間', 'floor_terrazzo', 'show')], [(0, 'garage', .5, .5, '改裝車廠：把車開到這裡')]),
 (776, 3205, '星光 KTV', 'steel_dark', 'win_curtain', [('大廳', 'marble', 'front'), ('歡唱包廂 A', 'floor_carpet', 'ktv'), ('歡唱包廂 B', 'floor_carpet', 'ktv')], [(1, 'ktv', .5, .5, '包廂：點一首歌')]),
 (960, 3211, '鐵錨拳擊健身房', 'brick_pink', 'win_dark', [('拳擊場', 'floor_gym', 'boxing'), ('重訓區', 'floor_gym', 'gym')], [(0, 'gym', .2, .5, '拳擊場：鍛鍊體力')]),
 (1074, 3229, '龍王娛樂城', 'steel_red', 'win_curtain', [('吃角子老虎區', 'floor_carpet', 'casino'), ('牌桌區', 'floor_carpet', 'casino2'), ('貴賓廳', 'floor_carpet', 'vip')], [(0, 'slot', .5, .15, '吃角子老虎：投幣 100'), (0, 'bar', .85, .5, '吧台：喝一杯')]),
 (1304, 2829, '漁火海產樓', 'town_beige', 'win_warm', [('用餐區', 'floor_wood', 'seafood'), ('宴會廳', 'floor_carpet', 'banquet')], [(0, 'food', .5, .5, '海產樓：吃一頓')]),
 (360, 3099, '浪人服飾', 'town_brown', 'win_teal', [('男裝與街頭', 'floor_wood', 'wear'), ('試衣間', 'floor_carpet', 'wear')], [(0, 'wardrobe', .5, .5, '服飾店：換裝')]),
 (394, 3245, '西岸走私倉庫', 'container', 'win_dark', [('貨場', 'concrete', 'smuggle'), ('帳房', 'floor_wood', 'chief2')], [(0, 'stash', .5, .2, '走私貨：拿走現金'), (1, 'job', .2, .5, '委託人：接工作')]),
 (1349, 2401, '雨港電台', 'white', 'win_blue', [('大廳', 'marble', 'front'), ('播音室', 'floor_carpet', 'radio'), ('編輯部', 'floor_carpet', 'office')], [(1, 'dj', .5, .2, '播音台：換音樂')]),
 (1066, 3376, '仁愛二手車行', 'steel_blue', 'win_teal', [('展場', 'floor_terrazzo', 'show'), ('辦公室', 'floor_carpet', 'office')], [(0, 'cars', .5, .5, '車行：試開一輛車')]),
 (847, 3339, '南榮生鮮超市', 'town_green', 'win_teal', [('賣場', 'floor_terrazzo', 'konbini'), ('倉庫', 'concrete', 'store')], [(0, 'food', .5, .5, '超市：買熱食')])]
THEME = {}
for c_ in CITY:
    q = [(math.hypot(b['p'].centroid.x - c_[0], b['p'].centroid.y - c_[1]), i) for i, b in enumerate(B) if not b['n']]; d_, i_ = min(q)
    if d_ < 6: THEME[i_] = c_
    else: say('no block for', c_[2])
ATT = {'atm': ('atm',), 'bar': ('bar',), 'dj': ('djbooth',), 'claw': ('claw',), 'arcade': ('arcade',), 'slot': ('slot',), 'bed': ('dbed',), 'police': ('reception',), 'info': ('reception',), 'vault': ('gold',), 'med': ('reception', 'medbed'), 'shopw': ('cashier',), 'ammo': ('ammo',), 'food': ('cashier', 'fishtank', 'roundt'), 'wardrobe': ('mirror', 'clothes'), 'stash': ('cash',), 'gym': ('weights', 'ring'), 'ktv': ('karaoke',), 'cells': ('jail',), 'job': ('desk',)}
OFF = {'gold': 1.7, 'dbed': 1.35, 'ring': 3.4, 'karaoke': 1.6, 'jail': 2.0, 'reception': 1.3, 'bar': 1.3, 'desk': 1.3, 'roundt': 1.9, 'djbooth': 1.3}
def themed(b, c):
    """a hall with one use per floor; everything is set out in the frame of the block"""
    global furnish_out
    x_, z_, name, wall, win, plan, use = c; fh = 4 if len(plan) > 3 or b['f'] < 4 else 5; n0, l0, r0, f0 = len(LM['doors']), len(LM['lifts']), len(LM['rooms']), len(LM['furn'])
    r = hall(b, len(plan), fh, wall, win, name, [q[0] for q in plan], per=5, ww=3.8, typ=2 if win in ('win_teal', 'win_blue') else 1, doors_every=60, wy=(.8, 3.0))
    if r is None or r[0] is None: say('blocked', name); return r
    base, h = r; y0 = 8 + base; p = b['p']; mr = np.array(p.minimum_rotated_rectangle.exterior.coords)[:4]
    if np.hypot(*(mr[1] - mr[0])) < np.hypot(*(mr[2] - mr[1])): mr = np.roll(mr, -1, 0)
    u = mr[1] - mr[0]; L = np.hypot(*u); u /= L; v = mr[3] - mr[0]; Wd = np.hypot(*v); v /= Wd; o = mr[0]; loc = lambda x, z: (float((np.array([x, z]) - o) @ u), float((np.array([x, z]) - o) @ v)); ins = 1.75
    doors = [loc(d[0], d[1]) for d in LM['doors'][n0:]]; lifts = [loc(l[1], l[2]) for l in LM['lifts'][l0:]]; keep_ = LM['furn'][f0:]; LM['furn'] = LM['furn'][:f0]; n1 = len(LM['doors']); A0, B0, A1, B1 = ins, ins, L - ins, Wd - ins
    for use_f, kd, uu, vv, lab in use: t = o + u * L * uu + v * Wd * vv; spot_(kd, t[0], y0 + use_f * fh, t[1], lab, 2.8)
    m, sub, x0, z0 = cellmask(p); inn = nd.binary_erosion(m, structure=_E3); zi, xi = np.nonzero(inn); Zc, Xc = zi + z0, xi + x0; q_ = np.c_[Xc + .5, Zc + .5] - o; Uc, Vc = q_ @ u, q_ @ v; mine = []
    for k, (nm, fl, kind) in enumerate(plan):
        yb = y0 + k * fh; hold = LM['furn']; LM['furn'] = []; keep_out = (doors if not k else []) + lifts; got = []
        if k: q = V[Zc, Xc, yb - 1]; V[Zc, Xc, yb - 1] = np.where(q == ID['ceil_light'], q, ID[fl])
        else: S[Zc, Xc] = ID[fl]
        lv = lifts[0][1] if lifts else Wd / 2; ca, cb = min(lv, Wd / 2) - 1.7, max(lv, Wd / 2) + 1.7; zs = []
        for z in ZONES.get(kind, [(0, 0, 1, 1, kind, None, '')]):
            if z[0] == 'row':
                _, sd, w_, kd, lab = z; lo, hi = (B0, ca) if sd == 'n' else (cb, B1); n = max(1, int(round((A1 - A0) / w_)))
                if hi - lo > 3: zs += [(A0 + (A1 - A0) * i / n, lo, A0 + (A1 - A0) * (i + 1) / n, hi, kd, 's' if sd == 'n' else 'n', f'{lab}#{(k + 1) * 100 + (0 if sd == "n" else 20) + i + 1}') for i in range(n)]
            elif z[0] == 'mid': zs.append((A0, ca, A1, cb, z[1], None, ''))
            else: zs.append((A0 + (A1 - A0) * z[0], B0 + (B1 - B0) * z[1], A0 + (A1 - A0) * z[2], B0 + (B1 - B0) * z[3], *z[4:]))
        open_ = []; walls = []
        for a0, b0, a1, b1, kd, sd, lab in zs:
            if not sd: continue
            door = {'n': ((a0 + a1) / 2, b0), 's': ((a0 + a1) / 2, b1), 'w': (a0, (b0 + b1) / 2), 'e': (a1, (b0 + b1) / 2)}[sd]
            t = o + u * door[0] + v * door[1]
            if not (0 <= int(t[0]) < W) or V[int(t[1]), int(t[0]), yb] != ID['indoor']: door = None      # the outline cuts this corner off
            else: open_.append((*door, sd))
            for s_, (e0, e1, c, run) in {'n': (a0, a1, b0, 0), 's': (a0, a1, b1, 0), 'w': (b0, b1, a0, 1), 'e': (b0, b1, a1, 1)}.items():
                if (c < A0 + .5 or c > A1 - .5) if run else (c < B0 + .5 or c > B1 - .5): continue
                walls.append((e0, e1, c, run))
        for e0, e1, c, run in walls:
            al, ac = (Vc, Uc) if run else (Uc, Vc); w = (np.abs(ac - c) < .56) & (al > e0 - 1.6) & (al < e1 + .5) & (al > .9)
            for d0, d1 in keep_out: w &= np.hypot(Uc - d0, Vc - d1) > 2.2
            for d0, d1, _ in open_: w &= np.hypot(Uc - d0, Vc - d1) > 1.25
            w &= V[Zc, Xc, yb] == ID['indoor']
            for y in range(yb, yb + fh - 1): V[Zc[w], Xc[w], y] = ID['wall_in']
        for a0, b0, a1, b1, kd, sd, lab in zs:
            i0 = .5 if sd else 0; furnish(kd, a0 + (i0 if a0 > A0 + .5 else 0), b0 + (i0 if b0 > B0 + .5 else 0), a1 - (i0 if a1 < A1 - .5 else 0), b1 - (i0 if b1 < B1 - .5 else 0), yb, keep_out + [q[:2] for q in open_], fh)
            if lab: t = o + u * (a0 + a1) / 2 + v * (b0 + b1) / 2; LM['rooms'].append((name, lab.split('#')[0], int((lab + '#0').split('#')[1]), float(t[0]), float(t[1]), (a1 - a0) / 2, (b1 - b0) / 2, math.atan2(u[1], u[0]), yb, fh, k + 1))
        for d0, d1, sd in open_:
            t = o + u * d0 + v * d1; n_ = v if sd in 'ns' else u
            if len(zs) > 3 or 1: LM['doors'].append((float(t[0]), float(t[1]), yb, math.atan2(n_[1], n_[0]), 1, 2.1))
        got = LM['furn']; LM['furn'] = hold
        for kd, y, x, z, a in got:
            t = o + u * x + v * z; dv = u * math.cos(a) + v * math.sin(a)
            if 0 <= int(t[0]) < W and V[int(t[1]), int(t[0]), y] == ID['indoor'] and V[int(t[1]), int(t[0]), y + 1] == ID['indoor']:
                f_ = (kd, y, float(t[0]), float(t[1]), math.atan2(dv[1], dv[0]) % (2 * PI_)); LM['furn'].append(f_); mine.append(f_)
                if kd == 'turntable': NB['props'].append(['car', f_[2], y, f_[3], f_[4], len([q for q in NB['props'] if q[0] == 'car'])])
    LM['doors'], ind_ = LM['doors'][:n1], LM['doors'][n1:]
    # points of use stand in front of the thing they belong to
    for i in range(len(use)):
        s_ = NB['spots'][len(NB['spots']) - len(use) + i]; want = ATT.get(s_[0]); 
        if not want: continue
        c_ = [f for f in mine if f[0] in want and abs(f[1] - s_[2]) < .5]; c_.sort(key=lambda f: (want.index(f[0]), math.hypot(f[2] - s_[1], f[3] - s_[3])))
        for f in c_:
            d_, a_ = OFF.get(f[0], 1.15), f[4] + (PI_ / 2 if f[0] == 'dbed' else 0); x, z = f[2] + math.cos(a_) * d_, f[3] + math.sin(a_) * d_
            if V[int(z), int(x), int(f[1])] == ID['indoor']: s_[1], s_[3] = round(x, 2), round(z, 2); LM['furn'][:] = [q for q in LM['furn'] if q is f or q[0] in ('rug', 'disco', 'neon') or abs(q[1] - f[1]) > .5 or math.hypot(q[2] - x, q[3] - z) > .75]; break
        else: say('spot stays', name, s_[0], [f[0] for f in mine if abs(f[1] - s_[2]) < .5][:5])
    LM['furn'] += keep_
    for d in LM['doors'][n0:]:
        if name in ('黑潮改裝車廠', '仁愛二手車行'):      # a wide opening for cars
            nx, nz = math.cos(d[3]), math.sin(d[3])
            for q in np.arange(-2.6, 2.61, .4):
                for w_ in np.arange(-2.6, 1.2, .4):
                    x, z = int(d[0] - nz * q + nx * w_), int(d[1] + nx * q + nz * w_)
                    if BID[z, x]: V[z, x, y0:y0 + 4] = ID['indoor']
    if name in ('黑潮改裝車廠', '仁愛二手車行'): del LM['doors'][n0:]
    LM['doors'] += ind_
    named[name] = [(p.centroid.x, p.centroid.y, y0, h, p)]; return r
