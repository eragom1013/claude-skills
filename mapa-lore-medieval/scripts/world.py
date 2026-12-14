"""THE WORLD: geography of an existing fantasy world, drawn as OUR OWN interpretation.

Middle-earth (Terra-média), Third Age. Coordinates are map units, x grows east, y grows SOUTH.
Nothing here is traced from an official map: it is a free sketch of the relative positions the books
describe (the Shire west of the Misty Mountains, Mordor walled in by mountains in the south-east...).
Coasts are roughened procedurally, so the shapes are ours.

To make another world (e.g. Westeros), write a new file with the same names and point atlas.py at it.
"""

NAME = "TERRA-MÉDIA"
X0, X1, Y0, Y1 = -14.0, 100.0, -4.0, 72.0     # map window
K = 62.0                                        # px per unit (keep the map under ~50 MP)

# one big landmass: west coast north -> south, then closed far off-map to the east
LAND = [(9, -12), (9, -2), (11, 4), (10, 8), (12, 11), (14, 14), (13.5, 16),
        (17, 17.2), (20, 18.3), (22.6, 19.2), (20.5, 20.4), (17, 20.6), (14, 21.6),   # Gulf of Lune
        (12, 24), (11, 28), (12, 32), (10, 36), (11, 40), (14, 43), (17, 46), (20, 48.6),
        (23, 51), (27, 53), (31, 55.5), (35, 57), (38, 58.2), (40, 60.5), (41, 62.8),  # Belfalas cape
        (43.5, 60.6), (46, 58.4), (49, 57), (53, 57.2), (57, 58.6), (60, 61), (62, 64.5),
        (64, 67.5), (66, 72), (67, 90), (130, 90), (130, -12)]
ISLANDS = [[(37.2, 64.6), (38.6, 64.1), (39.0, 65.2), (37.6, 65.6)]]           # Tol Falas
LAKES = {
    "rhun": [(81, 25), (84, 23.2), (88.5, 23.6), (91, 26), (90, 29.2), (86.5, 30.4), (83, 29.6), (80.8, 27.4)],
    "nurnen": [(80.5, 53.5), (83, 52.2), (87, 52.6), (88, 54.2), (85.5, 55.6), (82, 55.4)],
    "hithoel": [(59.2, 37.6), (60.2, 37.3), (60.6, 39.0), (59.8, 39.6)],
    "longo": [(77.6, 15.2), (78.6, 15), (78.9, 17.4), (77.9, 17.6)],
}
RIVERS = {   # source -> mouth; width grows downstream
    "anduin": [(53, -3), (54, 6), (55, 12), (55.5, 18), (55, 24), (56, 30), (57.5, 34), (59.2, 37.4),
               (60.4, 39.6), (60.9, 40.6), (62, 43), (64, 45), (66, 47), (66.5, 50), (64.5, 54), (62.5, 58), (61, 61.4)],
    "brandevin": [(31, 10), (32, 16), (31.5, 22), (30, 28), (28, 34), (25, 40), (22, 45), (20.2, 48.4)],
    "isen": [(45.3, 40.5), (44, 44), (40, 48), (35.5, 52.5), (33, 56)],
    "celebrant": [(48.5, 30.5), (51, 31.4), (53.5, 32.2), (56, 31)],
    "rapido": [(77.5, 12), (78, 15), (78.4, 17.6), (80, 21), (82, 23.6)],
    "fonte_cinzenta": [(44, 22), (40, 28), (36, 34), (31, 40), (26, 45), (22.5, 50)],
}
MOUNTAINS = {   # ranges: peaks are drawn along these lines (north first so southern peaks overlap)
    "luin_n": [(13, 1), (14.5, 6), (15.6, 11.5)],
    "luin_s": [(15.4, 23.5), (15.2, 29), (14.4, 35)],
    "sombrias": [(47, -2), (46.6, 4), (46.2, 10), (45.7, 16), (46, 22), (46.6, 28), (46.2, 33), (45.3, 39)],
    "cinzentas": [(50, 4), (56, 3.2), (62, 3.6), (68, 4.4), (73, 5.6)],
    "brancas": [(44.5, 45.6), (48, 44.8), (52, 45.4), (56, 45.8), (59.5, 46.3), (61.2, 46.6)],
    "cinzas": [(72.2, 39.6), (75, 39.4), (80, 39.4), (86, 40), (92, 41), (101, 41.4)],                     # Ered Lithui
    "sombra": [(70.2, 42.4), (69.8, 44.5), (69.9, 48.6), (70.4, 53.5), (73, 56.8), (79, 58), (86, 58.4), (92, 58), (101, 58.6)],
}
PEAKS = {"erebor": (77.2, 11.2, 1.7), "orodruin": (76.6, 49.0, 2.0)}     # lone mountains: x, y, size
FORESTS = {
    "trevas": [(58, 8), (66, 7), (72, 8), (73, 14), (72, 22), (71, 30), (68, 34), (62, 34), (59, 30), (58, 22), (58, 14)],
    "lorien": [(51, 30.6), (53.4, 30.4), (54.6, 32), (53.8, 33.8), (51.6, 34), (50.8, 32.4)],
    "fangorn": [(46.4, 36.4), (49.6, 36.2), (50.8, 38.6), (49.6, 41), (47, 41.2), (46.2, 38.8)],
    "velha": [(30.2, 22.6), (32.4, 22.4), (32.8, 24.4), (30.6, 24.8)],
}
# regions that can be painted (gold or red) with a sweep, and are cross-hatched on the map
REGIONS = {
    "condado": [(23.6, 18.2), (27.5, 17.2), (30.8, 18.2), (31.4, 22.2), (30.6, 25.8), (26.5, 26.6), (23.4, 24.6), (22.8, 21)],
    "mordor": [(70.6, 40.4), (80, 39.8), (92, 41.2), (104, 41.4), (104, 58.6), (79, 57.8), (73, 56.6), (70.4, 53.4), (70, 47)],
}
PLACES = {   # name: (x, y)
    "bolsao": (27.0, 21.4), "bri": (35.0, 22.6), "valfenda": (43.6, 19.4), "moria": (46.0, 29.6),
    "lorien": (52.6, 32.2), "amon_hen": (59.4, 39.9), "rauros": (60.9, 40.6), "isengard": (45.3, 40.4),
    "edoras": (50.2, 43.6), "minas_tirith": (63.2, 47.4), "osgiliath": (66.1, 47.1), "orodruin": (76.6, 49.0),
    "barad_dur": (83.0, 45.2), "erebor": (77.2, 11.2), "portos": (21.6, 19.4), "dol_guldur": (61.2, 30.4),
    "dol_amroth": (43.4, 60.4), "pantanos": (66, 38.6), "valle": (78, 13.4),
}
DARK_RANGES = ["cinzas", "sombra"]          # Mordor: black, jagged, no snow
SNOW_RANGES = ["sombrias", "cinzentas", "brancas", "luin_n", "luin_s"]
HILLS = {   # (x, y, size) little rounded or rocky hills
    "emyn_muil": [(60.6, 36.4, .8), (61.8, 36.2, .7), (62.8, 36.8, .8), (63.8, 37.3, .6), (61.4, 37.4, .6), (62.6, 37.9, .5)],
    "colinas_tempo": [(38.2, 18.6, .6), (38.8, 19.8, .5), (38.0, 20.8, .55)],
    "colinas_tumulos": [(31.2, 25.6, .5), (32.2, 26.2, .45), (31.6, 26.9, .45)],
    "colinas_ferro": [(88.5, 9.4, .7), (90, 9.0, .8), (91.5, 9.6, .7), (93, 9.2, .6)],
    "emyn_beraid": [(19.6, 21.8, .5), (20.4, 22.4, .45)],
    "terras_marrons": [(63.5, 31.5, .45), (65, 32.2, .4), (64.2, 33.2, .45)],
}
MARSHES = [(65.2, 38.4), (66.4, 38.9), (65.6, 39.5), (66.9, 38.1), (64.6, 39.1)]
FOREST_KIND = {"trevas": "dark", "lorien": "gold", "fangorn": "old", "velha": "old"}
# drawn places: kind, x, y, size (units). Drawn after mountains and trees, which keep clear of them.
SITES = [("holes", 27.0, 21.6, 1.0), ("village", 35.0, 22.6, 0.8), ("house", 43.4, 19.6, 0.9), ("gate", 45.4, 29.8, 0.8),
         ("orthanc", 45.3, 40.6, 1.2), ("hall", 50.2, 43.8, 0.9), ("minas_tirith", 63.0, 47.6, 1.5), ("ruin", 66.1, 47.2, 0.7),
         ("black_gate", 71.0, 40.6, 1.2), ("morgul", 68.6, 46.4, 0.9), ("barad_dur", 83.0, 45.2, 2.4), ("village", 78.0, 13.6, 0.6),
         ("havens", 21.4, 19.6, 0.8), ("dark_fort", 61.2, 30.6, 0.9), ("castle", 43.4, 60.4, 1.0)]
LAVA = [[(78.6, 49.2), (80.0, 50.4), (81.6, 51.2)], [(74.4, 49.2), (73.4, 50.6)]]
SHIPS = [(-3.5, 22.0, 1.0, 1), (28.0, 63.6, 0.9, -1)]
SERPENT = (6.0, 62.0, 1.0)
CARTOUCHE = (-3.6, 47.0, 15.0, 8.4)        # centre x, y, width, height (units)
DOTS = []
# map lettering: (text, x, y, font, size px, letter spacing)
LABELS = [
    ("BELEGAER", -2.5, 31.5, "italic", 120, 26), ("O GRANDE MAR", -2.5, 34.6, "italic", 52, 12),
    ("ERIADOR", 30, 34.5, "caps", 120, 34), ("RHOVANION", 80, 32.5, "caps", 90, 26),
    ("ROHAN", 55.0, 41.4, "caps", 84, 24), ("GONDOR", 53, 51.8, "caps", 100, 28), ("MORDOR", 86.5, 53.0, "capsb", 120, 34),
    ("HARAD", 82, 66, "caps", 100, 30), ("RHÛN", 94, 18, "caps", 80, 22), ("FORODWAITH", 32, 1.5, "caps", 80, 26),
    ("FLORESTA DAS TREVAS", 65.4, 19.6, "caps", 46, 10), ("O CONDADO", 27, 25.0, "caps", 40, 8),
    ("MONTANHAS SOMBRIAS", 41.0, 12.0, "italic", 40, 8), ("MONTANHAS BRANCAS", 52.6, 49.0, "italic", 36, 7),
    ("MAR DE RHÛN", 86, 32, "italic", 40, 8), ("ANDUIN", 52.6, 22.4, "italic", 38, 10), ("BAÍA DE BELFALAS", 50, 61.2, "italic", 44, 9),
    ("GORGOROTH", 84.5, 50.2, "italic", 44, 12), ("PÂNTANOS MORTOS", 66.2, 37.0, "italic", 28, 5),
    ("VALFENDA", 43.4, 21.0, "serif", 34, 6), ("BRI", 35.0, 24.0, "serif", 32, 6), ("ISENGARD", 45.3, 42.4, "serif", 32, 6),
    ("EDORAS", 50.2, 45.0, "serif", 30, 6), ("MINAS TIRITH", 61.6, 49.4, "serif", 32, 6), ("OSGILIATH", 66.6, 48.6, "serif", 26, 5),
    ("BARAD-DÛR", 83.0, 46.8, "serif", 40, 8), ("MONTE DA PERDIÇÃO", 76.6, 50.6, "serif", 30, 5),
    ("O PORTÃO NEGRO", 71.4, 42.2, "serif", 26, 5), ("MINAS MORGUL", 67.0, 47.6, "serif", 24, 5),
    ("EREBOR", 77.2, 8.0, "serif", 34, 6), ("PORTOS CINZENTOS", 19.6, 22.4, "serif", 28, 5), ("DOL GULDUR", 61.4, 32.0, "serif", 28, 5),
    ("MORIA", 43.4, 30.6, "serif", 30, 6), ("LÓRIEN", 52.6, 35.2, "serif", 28, 5), ("DOL AMROTH", 43.4, 62.4, "serif", 28, 5),
    ("BOLSÃO", 27.0, 22.8, "serif", 26, 5),
]
COMPASS = (-4.5, 10.0, 3.6)    # x, y, radius in units
