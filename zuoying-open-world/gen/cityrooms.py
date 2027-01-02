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
 (3565, 1289, '港都商業銀行', 'granite', 'win_dark', [('營業大廳', 'marble', 'bankhall'), ('地下金庫（示意層）', 'steel_dark', 'vault'), ('行員辦公室', 'floor_carpet', 'office')], [(0, 'atm', .06, .5, '提款機'), (1, 'vault', .5, .42, '金庫：開始搬運')]),
 (4162, 841, '夜潮夜總會', 'steel_dark', 'win_curtain', [('舞池', 'floor_wood', 'club'), ('貴賓包廂', 'floor_carpet', 'vip')], [(0, 'dj', .12, .5, 'DJ 台：換音樂'), (0, 'bar', .5, .22, '吧台：喝一杯')]),
 (3935, 1138, '蓮潭大飯店', 'cream', 'win_curtain', [('大廳', 'marble', 'front'), ('客房 2F', 'floor_carpet', 'hotel'), ('客房 3F', 'floor_carpet', 'hotel'), ('頂樓套房', 'floor_wood', 'vip')], [(1, 'bed', .5, .3, '客房：休息'), (0, 'info', .5, .36, '櫃台：旅遊資訊')]),
 (4551, 475, '蓮潭分局', 'town_white', 'win_blue', [('報案大廳', 'floor_terrazzo', 'police'), ('拘留室', 'concrete', 'jailf'), ('刑事組', 'floor_carpet', 'office')], [(0, 'police', .4, .36, '報案台：繳清罰款'), (1, 'cells', .5, .5, '拘留室')]),
 (4288, 799, '霓虹遊藝場', 'steel_blue', 'win_curtain', [('夾娃娃機與撞球', 'floor_carpet', 'arcade'), ('大型電玩', 'floor_carpet', 'arcade2'), ('網咖', 'floor_carpet', 'netcafe')], [(0, 'claw', .5, .16, '夾娃娃機：投幣 50'), (1, 'arcade', .5, .84, '街機：打一局')]),
 (5154, 1370, '半屏綜合醫院', 'white', 'win_teal', [('急診室', 'floor_terrazzo', 'emerg'), ('病房', 'floor_terrazzo', 'ward'), ('手術與檢驗', 'wall_tile', 'med'), ('行政', 'floor_carpet', 'office')], [(0, 'med', .5, .5, '急診：治療')]),
 (3796, 1142, '老船長獵具行', 'brick_red', 'win_dark', [('賣場', 'floor_wood', 'gunshop'), ('彈藥倉', 'concrete', 'smuggle')], [(0, 'shopw', .78, .66, '老船長獵具行：買武器'), (1, 'ammo', .5, .5, '彈藥箱：補滿彈藥與護甲')]),
 (4146, 778, '蓮池二十四便利店', 'town_white', 'win_teal', [('賣場', 'floor_terrazzo', 'konbini'), ('倉庫', 'concrete', 'store')], [(0, 'food', .5, .5, '便利店：買熱食'), (0, 'atm', .07, .5, '提款機')]),
 (4610, 1699, '黑潮改裝車廠', 'steel_red', 'win_dark', [('改裝車間', 'concrete', 'mod'), ('展示間', 'floor_terrazzo', 'show')], [(0, 'garage', .5, .5, '改裝車廠：把車開到這裡')]),
 (5187, 1495, '星光 KTV', 'steel_dark', 'win_curtain', [('大廳', 'marble', 'front'), ('歡唱包廂 A', 'floor_carpet', 'ktv'), ('歡唱包廂 B', 'floor_carpet', 'ktv')], [(1, 'ktv', .5, .5, '包廂：點一首歌')]),
 (3879, 827, '鐵錨拳擊健身房', 'brick_pink', 'win_dark', [('拳擊場', 'floor_gym', 'boxing'), ('重訓區', 'floor_gym', 'gym')], [(0, 'gym', .2, .5, '拳擊場：鍛鍊體力')]),
 (5750, 802, '龍王娛樂城', 'steel_red', 'win_curtain', [('吃角子老虎區', 'floor_carpet', 'casino'), ('牌桌區', 'floor_carpet', 'casino2'), ('貴賓廳', 'floor_carpet', 'vip')], [(0, 'slot', .5, .15, '吃角子老虎：投幣 100'), (0, 'bar', .85, .5, '吧台：喝一杯')]),
 (3956, 1185, '漁火海產樓', 'town_beige', 'win_warm', [('用餐區', 'floor_wood', 'seafood'), ('宴會廳', 'floor_carpet', 'banquet')], [(0, 'food', .5, .5, '海產樓：吃一頓')]),
 (3694, 396, '浪人服飾', 'town_brown', 'win_teal', [('男裝與街頭', 'floor_wood', 'wear'), ('試衣間', 'floor_carpet', 'wear')], [(0, 'wardrobe', .5, .5, '服飾店：換裝')]),
 (3839, 1447, '埤仔頭走私倉庫', 'container', 'win_dark', [('貨場', 'concrete', 'smuggle'), ('帳房', 'floor_wood', 'chief2')], [(0, 'stash', .5, .2, '走私貨：拿走現金'), (1, 'job', .2, .5, '委託人：接工作')]),
 (4044, 451, '蓮潭電台', 'white', 'win_blue', [('大廳', 'marble', 'front'), ('播音室', 'floor_carpet', 'radio'), ('編輯部', 'floor_carpet', 'office')], [(1, 'dj', .5, .2, '播音台：換音樂')]),
 (4720, 1616, '翠華二手車行', 'steel_blue', 'win_teal', [('展場', 'floor_terrazzo', 'show'), ('辦公室', 'floor_carpet', 'office')], [(0, 'cars', .5, .5, '車行：試開一輛車')]),
 (3534, 760, '左營生鮮超市', 'town_green', 'win_teal', [('賣場', 'floor_terrazzo', 'konbini'), ('倉庫', 'concrete', 'store')], [(0, 'food', .5, .5, '超市：買熱食')])]
NOLD = len(CITY)      # the houses below are chosen near a place of the new map (given in its own frame)
CITY += [(x_ - OX, z_ - OZ, *r_) for x_, z_, *r_ in [
 (7335, 3300, '楠梓站前便利店', 'town_white', 'win_teal', [('賣場', 'floor_terrazzo', 'konbini'), ('倉庫', 'concrete', 'store')], [(0, 'food', .5, .5, '便利店：買熱食'), (0, 'atm', .07, .5, '提款機')]),
 (6480, 3990, '後勁改裝車廠', 'steel_red', 'win_dark', [('改裝車間', 'concrete', 'mod'), ('展示間', 'floor_terrazzo', 'show')], [(0, 'garage', .5, .5, '改裝車廠：把車開到這裡')]),
 (7180, 3600, '楠梓街分局', 'town_white', 'win_blue', [('報案大廳', 'floor_terrazzo', 'police'), ('拘留室', 'concrete', 'jailf'), ('刑事組', 'floor_carpet', 'office')], [(0, 'police', .4, .36, '報案台：繳清罰款'), (1, 'cells', .5, .5, '拘留室')]),
 (5230, 4700, '後勁溪綜合醫院', 'white', 'win_teal', [('急診室', 'floor_terrazzo', 'emerg'), ('病房', 'floor_terrazzo', 'ward'), ('手術與檢驗', 'wall_tile', 'med')], [(0, 'med', .5, .5, '急診：治療')]),
 (6960, 3330, '都會獵具行', 'brick_red', 'win_dark', [('賣場', 'floor_wood', 'gunshop'), ('彈藥倉', 'concrete', 'smuggle')], [(0, 'shopw', .78, .66, '都會獵具行：買武器'), (1, 'ammo', .5, .5, '彈藥箱：補滿彈藥與護甲')]),
 (4950, 3350, '德民拳擊健身房', 'brick_pink', 'win_dark', [('拳擊場', 'floor_gym', 'boxing'), ('重訓區', 'floor_gym', 'gym')], [(0, 'gym', .2, .5, '拳擊場：鍛鍊體力')]),
 (3930, 3010, '藍田服飾', 'town_brown', 'win_teal', [('男裝與街頭', 'floor_wood', 'wear'), ('試衣間', 'floor_carpet', 'wear')], [(0, 'wardrobe', .5, .5, '服飾店：換裝')]),
 (6700, 3700, '後勁老街海產樓', 'town_beige', 'win_warm', [('用餐區', 'floor_wood', 'seafood'), ('宴會廳', 'floor_carpet', 'banquet')], [(0, 'food', .5, .5, '海產樓：吃一頓')]),
 (4300, 4760, '右昌商業銀行', 'granite', 'win_dark', [('營業大廳', 'marble', 'bankhall'), ('地下金庫（示意層）', 'steel_dark', 'vault'), ('行員辦公室', 'floor_carpet', 'office')], [(0, 'atm', .06, .5, '提款機'), (1, 'vault', .5, .42, '金庫：開始搬運')]),
 (7550, 2900, '楠梓二手車行', 'steel_blue', 'win_teal', [('展場', 'floor_terrazzo', 'show'), ('辦公室', 'floor_carpet', 'office')], [(0, 'cars', .5, .5, '車行：試開一輛車')]),
 (3560, 3320, '高雄大學旁旅店', 'cream', 'win_curtain', [('大廳', 'marble', 'front'), ('客房 2F', 'floor_carpet', 'hotel'), ('客房 3F', 'floor_carpet', 'hotel')], [(1, 'bed', .5, .3, '客房：休息'), (0, 'info', .5, .36, '櫃台：旅遊資訊')]),
 (4600, 3900, '加昌遊藝場', 'steel_blue', 'win_curtain', [('夾娃娃機與撞球', 'floor_carpet', 'arcade'), ('大型電玩', 'floor_carpet', 'arcade2')], [(0, 'claw', .5, .16, '夾娃娃機：投幣 50'), (1, 'arcade', .5, .84, '街機：打一局')]),
 (5420, 10020, '裕誠 KTV', 'steel_dark', 'win_curtain', [('大廳', 'marble', 'front'), ('歡唱包廂 A', 'floor_carpet', 'ktv'), ('歡唱包廂 B', 'floor_carpet', 'ktv')], [(1, 'ktv', .5, .5, '包廂：點一首歌')]),
 (5068, 6044, '世運便利店', 'town_green', 'win_teal', [('賣場', 'floor_terrazzo', 'konbini'), ('倉庫', 'concrete', 'store')], [(0, 'food', .5, .5, '便利店：買熱食')]),
 (6150, 9900, '新莊仔夜總會', 'steel_dark', 'win_curtain', [('舞池', 'floor_wood', 'club'), ('貴賓包廂', 'floor_carpet', 'vip')], [(0, 'dj', .12, .5, 'DJ 台：換音樂'), (0, 'bar', .5, .22, '吧台：喝一杯')])]]
THEME = {}
ATT = {'atm': ('atm',), 'bar': ('bar',), 'dj': ('djbooth',), 'claw': ('claw',), 'arcade': ('arcade',), 'slot': ('slot',), 'bed': ('dbed',), 'police': ('reception',), 'info': ('reception',), 'vault': ('gold',), 'med': ('reception', 'medbed'), 'shopw': ('cashier',), 'ammo': ('ammo',), 'food': ('cashier', 'fishtank', 'roundt'), 'wardrobe': ('mirror', 'clothes'), 'stash': ('cash',), 'gym': ('weights', 'ring'), 'ktv': ('karaoke',), 'cells': ('jail',), 'job': ('desk',)}
OFF = {'gold': 1.7, 'dbed': 1.35, 'ring': 3.4, 'karaoke': 1.6, 'jail': 2.0, 'reception': 1.3, 'bar': 1.3, 'desk': 1.3, 'roundt': 1.9, 'djbooth': 1.3}
# ---- the real public halls get rooms in the same way; what is inside is invented, the outlines are not
FIT.update({
 'atrium': [('one', 'reception', .12, .5, 0), ('grid', 'lbench', 7, 6, 0), ('one', 'sculpt', .5, .3, 0), ('wall', 'plant', 'ew', 4)], 'shoe': [('wall', 'shoes', 'nw', 2.2), ('grid', 'lbench', 4, 3.4, 0), ('one', 'cashier', .85, .8, PI_)],
 'drug': [('grid', 'gondola', 2.4, 3.2, 0), ('wall', 'shelf', 'n', 2.2), ('one', 'cashier', .85, .8, PI_)], 'books': [('wall', 'bookwall', 'nw', 3.3), ('grid', 'shelf', 2.8, 3.2, 0), ('one', 'cashier', .85, .8, PI_), ('one', 'sofa', .2, .85, 0)],
 'sportg': [('wall', 'clothes', 'n', 1.9), ('wall', 'shoes', 'w', 2.2), ('grid', 'spinbike', 3, 3, 0), ('one', 'cashier', .85, .8, PI_)], 'bistro': [('wall', 'bar', 'n', 4.4, 1.2), ('grid', 'table', 3.2, 3.2, 0), ('wall', 'picture', 'e', 3, .02), ('one', 'plant', .9, .9, PI_)],
 'foodct': [('wall', 'foodbar', 'ns', 3.4, 1.0), ('grid', 'table', 3.4, 3.2, 0), ('wall', 'bins', 'e', 6)], 'cine': [('wall', 'tvwall', 'w', 1.5, .02), ('grid', 'seat', 1.5, 1.35, PI_)], 'cinel': [('one', 'reception', .15, .5, 0), ('grid', 'hightable', 6, 5, 0), ('wall', 'poster', 'ew', 3, .02), ('wall', 'vending', 'e', 2.4)],
 'checkin': [('grid', 'counter', 3.4, 7, 0), ('wall', 'seat', 'ns', 1.2, .7), ('wall', 'plant', 'w', 5), ('one', 'reception', .5, .5, PI_ / 2)], 'immig': [('grid', 'gate', 2.6, 6, 0), ('wall', 'pcdesk', 'e', 3, .8), ('wall', 'notice', 'ns', 5, .02)], 'waitl': [('wall', 'vending', 'e', 2.4), ('wall', 'tvwall', 'w', 4, .02), ('wall', 'plant', 'ns', 6), ('grid', 'waitrow', 3.2, 3.6, 0)],
 'duty': [('wall', 'drinks', 'n', 2.7), ('wall', 'shelf', 'e', 2.2), ('grid', 'gondola', 2.8, 3.4, 0), ('one', 'cashier', .5, .9, -PI_ / 2)], 'bag': [('grid', 'counter', 3, 7, 0), ('wall', 'bins', 'n', 7), ('wall', 'plant', 's', 6)], 'exh': [('one', 'sculpt', .5, .5, 0), ('wall', 'picture', 'nsew', 3.1, .02), ('grid', 'pedestal', 6, 5.5, 0), ('one', 'lbench', .3, .72, 0), ('one', 'lbench', .7, .28, 0)],
 'stacks': [('wall', 'bookwall', 'ns', 3.3), ('grid', 'shelf', 2.8, 2.6, 0)], 'read': [('wall', 'carrel', 'e', 1.9), ('wall', 'bookwall', 'n', 3.3), ('grid', 'table', 3.4, 3.2, 0)], 'playh': [('one', 'stage', .05, .5, 0), ('grid', 'seat', 1.7, 1.5, PI_)], 'dress': [('wall', 'mirror', 'n', 1.8, .02), ('wall', 'sink', 's', 2), ('grid', 'clothes', 3.4, 3.2, 0)], 'rehe': [('wall', 'mirror', 'n', 1.8, .02), ('one', 'piano', .2, .7, 0), ('grid', 'stool', 2.4, 2.4, 0)],
 'tickets': [('wall', 'teller', 'n', 2.5, .6), ('wall', 'vending', 'w', 2.4), ('grid', 'waitrow', 3.4, 5.4, 0), ('wall', 'plant', 's', 6), ('one', 'gate', .8, .4, 0), ('one', 'gate', .8, .6, 0)], 'busw': [('wall', 'teller', 'n', 2.5, .6), ('grid', 'waitrow', 3.2, 3.6, 0), ('wall', 'vending', 'e', 2.4), ('wall', 'notice', 's', 5, .02)], 'parkf': [('grid', 'scooterp', 3.4, 5.6, 0), ('wall', 'bins', 'n', 9)]})
SHOPF = {'wear', 'konbini', 'cafe', 'shoe', 'drug', 'books', 'sportg', 'bistro', 'arcade2', 'duty', 'exh', 'read'}
FIT.update({'mallc': [('grid', 'lbench', 8, 9, 0), ('grid', 'claw', 17, 9.6, 0), ('one', 'sculpt', .5, .5, 0), ('one', 'coffee', .28, .5, 0), ('one', 'hightable', .32, .42, 0), ('one', 'hightable', .32, .58, 0), ('one', 'reception', .72, .5, 0), ('grid', 'plant', 11, 7.4, 0), ('wall', 'vending', 'e', 2.6), ('wall', 'poster', 'ns', 4.6, .02)], 'galc': [('wall', 'picture', 'ns', 5, .02), ('grid', 'lbench', 9, 6, 0), ('grid', 'plant', 13, 6, 0)]})
def row_(v0, v1, side, use): n = len(use); return [(i / n, v0, (i + 1) / n, v1, k, side, f'{lab}#{(1 if side == "s" else 11) + i}' if lab in ('展廳', '影廳', '服飾店', '餐廳') else lab) for i, (k, lab) in enumerate(use)]
ZONES.update({
 'mall1': row_(0, .36, 's', [('wear', '服飾店'), ('konbini', '便利商店'), ('cafe', '咖啡店'), ('shoe', '鞋店'), ('drug', '藥妝店'), ('wear', '服飾店')]) + row_(.64, 1, 'n', [('drug', '藥妝店'), ('wear', '服飾店'), ('cafe', '咖啡店'), ('sportg', '運動用品店'), ('konbini', '便利商店')]) + [(0, .37, 1, .63, 'mallc', None, '')],
 'mall2': row_(0, .36, 's', [('wear', '服飾店'), ('wear', '服飾店'), ('books', '書店'), ('shoe', '鞋店'), ('sportg', '運動用品店')]) + row_(.64, 1, 'n', [('shoe', '鞋店'), ('wear', '服飾店'), ('books', '書店'), ('wear', '服飾店'), ('cafe', '咖啡店')]) + [(0, .37, 1, .63, 'mallc', None, '')],
 'mall3': row_(0, .34, 's', [('bistro', '餐廳')] * 5) + [(0, .36, 1, 1, 'foodct', None, '')], 'mall4': row_(0, .40, 's', [('cine', '影廳')] * 4) + [(0, .42, .55, 1, 'cinel', None, ''), (.57, .6, 1, 1, 'arcade2', 'w', '遊藝區')],
 'pier1': [(0, 0, .30, 1, 'checkin', None, ''), (.31, 0, .46, 1, 'immig', 'w', '證照查驗'), (.47, 0, .78, 1, 'waitl', 'w', '候船室'), (.79, 0, 1, 1, 'duty', 'w', '免稅商店')], 'pier2': [(0, 0, .34, 1, 'bag', None, '行李提領'), (.35, 0, .50, 1, 'immig', 'w', '證照查驗'), (.51, 0, 1, 1, 'waitl', None, '')],
 'pier3': [(0, 0, .2, .46, 'chief', 'e', '主管辦公室'), (0, .54, .2, 1, 'meet', 'e', '會議室'), (.21, 0, .6, 1, 'office', None, ''), (.62, 0, .8, 1, 'meet', 'w', '會議室'), (.81, 0, 1, 1, 'pantry', 'w', '茶水間')], 'pierw': [(0, 0, .5, 1, 'checkin', None, ''), (.51, 0, .7, 1, 'immig', 'w', '證照查驗'), (.71, 0, 1, 1, 'waitl', 'w', '候船室')],
 'gal1': [(0, 0, .56, 1, 'atrium', None, ''), (.58, 0, 1, .46, 'cafe', 'w', '咖啡店'), (.58, .54, 1, 1, 'books', 'w', '書店')], 'ym1': [(0, 0, .55, 1, 'front', None, ''), (.57, 0, 1, 1, 'books', 'w', '書店')], 'gal2': row_(0, .42, 's', [('exh', '展廳')] * 3) + row_(.58, 1, 'n', [('exh', '展廳')] * 3) + [(0, .43, 1, .57, 'galc', None, '')], 'gal3': [(0, 0, .58, 1, 'stacks', None, '書庫'), (.6, 0, 1, 1, 'read', 'w', '閱覽區')], 'gal4': [(0, 0, .68, 1, 'playh', 'e', '演藝廳'), (.7, 0, 1, .42, 'dress', 'w', '化妝室'), (.7, .58, 1, 1, 'rehe', 'w', '排練室')],
 'stn': [(0, 0, .66, 1, 'tickets', None, ''), (.68, 0, 1, .44, 'konbini', 'w', '便利商店'), (.68, .56, 1, 1, 'guard', 'w', '站務室')], 'meetf': [(0, 0, .6, 1, 'playh', 'e', '會議廳'), (.62, 0, 1, .44, 'meet', 'w', '會議室'), (.62, .56, 1, 1, 'lounge', 'w', '休息室')]})
F_T, F_C, F_W = 'floor_terrazzo', 'floor_carpet', 'floor_wood'
FIT.update({'plat': [], 'altar': [('one', 'pedestal', .5, .12, 0), ('wall', 'lantern', 'n', 3), ('one', 'reception', .5, .3, PI_ / 2), ('grid', 'stool', 2.6, 2.4, 0), ('wall', 'picture', 'ew', 3.4, .02), ('wall', 'cabinet', 's', 3)], 'craft': [('grid', 'gondola', 2.6, 3.4, 0), ('wall', 'produce', 'n', 2.4), ('one', 'cashier', .85, .8, PI_), ('wall', 'shelf', 'e', 2.2), ('wall', 'poster', 's', 4, .02)]})
HALLS = {
 '彩虹市集': ('彩虹市集', 'white', 'win_blue', [('商店街', 'marble', 'mall1'), ('服飾與生活', F_T, 'mall2'), ('餐廳', F_W, 'mall3'), ('影城', F_C, 'mall4')], dict(fh=5, roof='roof_white', per=6, ww=4.6, wy=(.8, 3.8), doors_every=26)),
 '高雄物產館-蓮潭旗艦店': ('高雄物產館 蓮潭旗艦店', 'stonebeige', 'win_teal', [('農特產賣場', F_T, 'craft'), ('展售與餐飲', F_W, 'foodct')], dict(fh=5, roof='roof_gray', per=5, ww=4.2, typ=2, wy=(.5, 4), doors_every=24)),
 '左營區公所': ('左營區公所', 'wall_tile', 'win_dark', [('洽公大廳', F_T, 'busw'), ('民政與戶政', F_C, 'office'), ('社會課', F_C, 'office'), ('禮堂', F_W, 'meetf')], dict(roof='roof_gray', per=4, ww=2.6, doors_every=24)),
 '四海一家餐飲部': ('四海一家', 'cream', 'win_curtain', [('宴會大廳', 'marble', 'banquet'), ('餐廳', F_W, 'mall3'), ('會議廳', F_C, 'meetf')], dict(fh=5, roof='roof_gray', per=5, ww=3, wy=(.9, 3.8), doors_every=26)),
 '高雄市立圖書館左新分館': ('高雄市立圖書館左新分館', 'steel_white', 'win_teal', [('服務大廳', 'marble', 'ym1'), ('開架書庫', F_C, 'gal3'), ('兒童閱覽區', F_W, 'gal3'), ('自修室', F_C, 'read'), ('展演空間', F_W, 'gal4')], dict(fh=5, roof='roof_green', per=4.6, ww=4, typ=2, wy=(.5, 4), doors_every=24)),
 '左營軍區故事館': ('左營軍區故事館', 'brick_red', 'win_dark', [('眷村文物展示', F_W, 'exh')], dict(fh=6, roof='roof_red', per=4.2, ww=1.9, wy=(1, 3.4), doors_every=22)),
 '蓮池潭水域運動中心': ('蓮池潭水域運動中心', 'white', 'win_teal', [('艇庫與報到處', 'concrete', 'store'), ('訓練室', 'floor_gym', 'gym')], dict(fh=5, roof='roof_blue', per=5, ww=4, typ=2, wy=(.6, 3.8), doors_every=22)),
 '啟明堂': ('啟明堂', 'brick_red', 'win_warm', [('正殿', 'marble', 'altar'), ('文昌殿', F_W, 'altar')], dict(fh=6, roof='roof_orange', per=4.4, ww=2.2, wy=(.8, 4), bw_='granite', doors_every=22)),
 '中正堂電影院': ('中正堂', 'cream', 'win_dark', [('大廳與放映廳', F_C, 'mall4')], dict(fh=8, roof='roof_gray', per=5, ww=2.2, wy=(1.2, 5), doors_every=24)),
 '左營分局': ('左營分局', 'wall_tile', 'win_blue', [('報案大廳', F_T, 'police'), ('偵查隊', F_C, 'office'), ('會議室', F_C, 'meetf')], dict(roof='roof_gray', per=4, ww=2.8, doors_every=24)) }
LM['own'] = list(HALLS)
def own_(h_):
    def f(b):      # wings joined only by a narrow passage become halls of their own
        p = b['p']; c = lambda q: themed({**b, 'p': q}, (0, 0, h_[0], h_[1], h_[2], h_[3], [], dict(h_[4]))); q = p.buffer(-3.2, join_style='mitre').buffer(3.2, join_style='mitre'); ps = sorted([r for r in polys(q) if r.area > 700], key=lambda r: -r.area)
        if len(ps) < 2: return c(p)
        for r in polys(p.difference(unary_union(ps).buffer(.3))):
            if r.area > 25: building(r, len(h_[3]) * h_[4].get('fh', 5) + 1, h_[1], h_[2], roof=h_[4]['roof'], per=h_[4]['per'], ww=h_[4]['ww'], fh=h_[4].get('fh', 5))
        return [c(r) for r in ps][0]
    return f
for k_, h_ in HALLS.items(): SPEC[k_] = own_(h_)
def themed(b, c):
    """a hall with one use per floor; everything is set out in the frame of the block"""
    global furnish_out
    x_, z_, name, wall, win, plan, use = c[:7]; kw = dict(per=5, ww=3.8, typ=2 if win in ('win_teal', 'win_blue') else 1, doors_every=60, wy=(.8, 3.0)); own = len(c) > 7; kw.update(c[7] if own else {}); fh = kw.pop('fh', 4 if len(plan) > 3 or b['f'] < 4 and not own else 5); n0, l0, r0, f0 = len(LM['doors']), len(LM['lifts']), len(LM['rooms']), len(LM['furn'])
    r = hall(b, len(plan), fh, wall, win, name, [q[0] for q in plan], **kw)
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
        open_ = []; walls = []; wide_ = []
        for a0, b0, a1, b1, kd, sd, lab in zs:
            if not sd: continue
            door = {'n': ((a0 + a1) / 2, b0), 's': ((a0 + a1) / 2, b1), 'w': (a0, (b0 + b1) / 2), 'e': (a1, (b0 + b1) / 2)}[sd]
            t = o + u * door[0] + v * door[1]
            if own:      # an outline with corners cut off: try along the same wall
                for fr in (.5, .35, .65, .2, .8, .1, .9):
                    dr = (a0 + (a1 - a0) * fr, door[1]) if sd in 'ns' else (door[0], b0 + (b1 - b0) * fr); t_ = o + u * dr[0] + v * dr[1]
                    if inn[max(0, int(t_[1]) - z0 - 1):int(t_[1]) - z0 + 2, max(0, int(t_[0]) - x0 - 1):int(t_[0]) - x0 + 2].sum() >= 9: door, t = dr, t_; break
            if not (0 <= int(t[0]) < W) or V[int(t[1]), int(t[0]), yb] != ID['indoor']: door = None      # the outline cuts this corner off
            elif own and kd in SHOPF:      # a shop front stands open to the corridor under a lettered beam
                hw = min(5.5, .37 * ((a1 - a0) if sd in 'ns' else (b1 - b0))); wide_.append((*door, hw, sd)); f_ = {'n': -v, 's': v, 'w': -u, 'e': u}[sd]; q = t + f_ * .98; tx = lab.split('#')[0] or name; tw = min(2 * hw, .74 * len(tx))
                LM['signs'].append(dict(t=tx, p=[round(float(q[0]), 2), round(yb + fh - 1.5, 2), round(float(q[1]), 2)], a=round(math.degrees(math.atan2(f_[0], f_[1])), 1), w=round(tw, 2), h=.7, c='#ffffff', b=['#24506e', '#7a2a22', '#2f6b4a', '#4a3a6e', '#8a5a1e'][len(wide_) % 5], v=0, sh=1, lit=.8))
            else: open_.append((*door, sd))
            for s_, (e0, e1, c, run) in {'n': (a0, a1, b0, 0), 's': (a0, a1, b1, 0), 'w': (b0, b1, a0, 1), 'e': (b0, b1, a1, 1)}.items():
                if (c < A0 + .5 or c > A1 - .5) if run else (c < B0 + .5 or c > B1 - .5): continue
                walls.append((e0, e1, c, run))
        for e0, e1, c, run in walls:
            al, ac = (Vc, Uc) if run else (Uc, Vc); w = (np.abs(ac - c) < .56) & (al > e0 - 1.6) & (al < e1 + .5) & (al > .9)
            for d0, d1 in keep_out: w &= np.hypot(Uc - d0, Vc - d1) > 2.2
            for d0, d1, sd in open_: w &= ~((np.abs((Uc if sd in 'ns' else Vc) - (d0 if sd in 'ns' else d1)) < 1.2) & (np.abs((Vc if sd in 'ns' else Uc) - (d1 if sd in 'ns' else d0)) < 2.4))      # through the wall next door as well
            w &= V[Zc, Xc, yb] == ID['indoor']
            gap = np.zeros(len(w), bool)
            for d0, d1, hw, sd in wide_: gap |= (np.abs((Uc if sd in 'ns' else Vc) - (d0 if sd in 'ns' else d1)) < hw) & (np.abs((Vc if sd in 'ns' else Uc) - (d1 if sd in 'ns' else d0)) < 2.4)
            for y in range(yb, yb + fh - 1): w_ = w & ~gap if y < yb + fh - 2 else w; V[Zc[w_], Xc[w_], y] = ID['wall_in']
        for a0, b0, a1, b1, kd, sd, lab in zs:
            i0 = .5 if sd else 0; furnish(kd, a0 + (i0 if a0 > A0 + .5 else 0), b0 + (i0 if b0 > B0 + .5 else 0), a1 - (i0 if a1 < A1 - .5 else 0), b1 - (i0 if b1 < B1 - .5 else 0), yb, keep_out + [q[:2] for q in open_ + wide_], fh)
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
        if name[-2:] in ('車廠', '車行'):      # a wide opening for cars
            nx, nz = math.cos(d[3]), math.sin(d[3])
            for q in np.arange(-2.6, 2.61, .4):
                for w_ in np.arange(-2.6, 1.2, .4):
                    x, z = int(d[0] - nz * q + nx * w_), int(d[1] + nx * q + nz * w_)
                    if BID[z, x]: V[z, x, y0:y0 + 4] = ID['indoor']
    if name[-2:] in ('車廠', '車行'): del LM['doors'][n0:]
    LM['doors'] += ind_
    named[name] = [(p.centroid.x, p.centroid.y, y0, h, p)]; return r
