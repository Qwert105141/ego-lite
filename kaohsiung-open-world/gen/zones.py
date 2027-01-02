"""The harbour is cut into fourteen windows and eleven lighter ones. Global metres: x east of 120.25 E, z south of 22.64 N; 1 cell = 1 m."""
MLON, MLAT, LON0, LAT0 = 102790., 110750., 120.25, 22.64
# id: name, x0, z0, W, D
ZONES = {
    'z1': ('一港口・哈瑪星・駁二・亞洲新灣區', 1280, 1488, 3968, 2416),
    'z2': ('中島・夢時代・旗津中段', 2240, 3904, 3712, 2240),
    'z3': ('前鎮漁港・過港隧道・第二至第四貨櫃中心', 4096, 6144, 3840, 2816),
    'z4': ('二港口・第五第六貨櫃中心・造船廠', 5184, 8960, 4064, 2336),
    'z5': ('洲際貨櫃中心・外海', 4544, 11296, 3840, 2240),
    'z6': ('洲際二期北端・外海防波堤', 3616, 9344, 1568, 1952),
    'z8': ('鐵錨海上平台（虛構）', -1792, 5120, 2048, 1952),       # invented: an offshore base in waters of its own, three kilometres off Cijin
    'z7': ('西子灣・第一港口防波堤', 448, 496, 1344, 2400),       # shares its south-east corner with z1
    # the corners the windows above leave out, so that the land of the joined map has no holes; no flight platform here
    'z9': ('旗津中段海岸', 3584, 6144, 512, 512),
    'z10': ('小港商港區', 7936, 7936, 1312, 1024),
    'z11': ('鳳鼻頭・臨海工業區', 8384, 11296, 864, 1440),
    'z12': ('中鋼・臨海工業區', 9248, 9088, 1504, 2624),       # the real road between the container port in the south and the city
    'z13': ('草衙・國道末端高架橋', 5952, 5632, 512, 512),       # one corner where the elevated road would run on nothing
    'z14': ('洲際路海堤', 4032, 11296, 512, 512),
    # the rest of the land inside the map: the city behind the port, kept light (real outlines and roads, no rooms)
    'i1': ('鹽埕・前金北側', 2304, 0, 2944, 1488),
    'i9': ('柴山北側', 512, 0, 1792, 1488),
    'i2': ('新興・三民', 5248, 0, 2752, 1952),
    'i2s': ('苓雅', 5248, 1952, 2752, 1952),
    'i3': ('三民東側', 8000, 0, 2752, 1952),
    'i3s': ('苓雅東側・鳳山西側', 8000, 1952, 2752, 1952),
    'i4': ('前鎮東側', 5952, 3904, 2400, 2240),
    'i5': ('前鎮・鳳山交界', 8352, 3904, 2400, 2240),
    'i6': ('高雄國際機場・小港北側', 7936, 6144, 2816, 1792),
    'i7': ('小港東側', 9248, 7936, 1504, 1152),
    'i8': ('鳳鼻頭東側・林園', 9248, 11712, 1504, 2112),
}
LIGHT = ('i1', 'i9', 'i2', 'i2s', 'i3', 'i3s', 'i4', 'i5', 'i6', 'i7', 'i8')
NOPLAT = ('z9', 'z10', 'z11', 'z12', 'z13', 'z14', *LIGHT)
PART_OF = dict(z9='z2', z13='z3', z14='z5', i1='c1', i9='z7', i2='c2', i2s='c2', i3='c3', i3s='c3', i4='c4', i5='c4', i6='c5', i7='c5', i8='z11')        # patches that belong to a neighbour as far as the player sees
def bounds(z):
    n, x, y, W, D = ZONES[z]
    return LAT0 - y / MLAT, LON0 + x / MLON, LAT0 - (y + D) / MLAT, LON0 + (x + W) / MLON
