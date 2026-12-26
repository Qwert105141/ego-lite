"""The harbour is cut into seven windows. Global metres: x east of 120.25 E, z south of 22.64 N; 1 cell = 1 m."""
MLON, MLAT, LON0, LAT0 = 102790., 110750., 120.25, 22.64
# id: name, x0, z0, W, D
ZONES = {
    'z1': ('一港口・哈瑪星・駁二・亞洲新灣區', 1280, 1488, 3968, 2416),
    'z2': ('中島・夢時代・旗津中段', 2240, 3904, 3712, 2240),
    'z3': ('前鎮漁港・過港隧道・第二至第四貨櫃中心', 4096, 6144, 3840, 2816),
    'z4': ('二港口・第五第六貨櫃中心・造船廠', 5184, 8960, 4064, 2336),
    'z5': ('洲際貨櫃中心・外海', 4544, 11296, 3840, 2240),
    'z6': ('洲際二期北端・外海防波堤', 3616, 9344, 1568, 1952),
    'z8': ('鐵錨島海軍基地（虛構）', 1568, 9344, 2048, 1952),       # invented: new land in the open sea, west of z6
    'z7': ('西子灣・第一港口防波堤', 448, 496, 1344, 2400),       # shares its south-east corner with z1
}
def bounds(z):
    n, x, y, W, D = ZONES[z]
    return LAT0 - y / MLAT, LON0 + x / MLON, LAT0 - (y + D) / MLAT, LON0 + (x + W) / MLON
