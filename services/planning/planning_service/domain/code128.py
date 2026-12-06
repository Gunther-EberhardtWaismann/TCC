from .errors import PlanningError

PATTERNS = (
    "212222", "222122", "222221", "121223", "121322", "131222", "122213", "122312", "132212", "221213",
    "221312", "231212", "112232", "122132", "122231", "113222", "123122", "123221", "223211", "221132",
    "221231", "213212", "223112", "312131", "311222", "321122", "321221", "312212", "322112", "322211",
    "212123", "212321", "232121", "111323", "131123", "131321", "112313", "132113", "132311", "211313",
    "231113", "231311", "112133", "112331", "132131", "113123", "113321", "133121", "313121", "211331",
    "231131", "213113", "213311", "213131", "311123", "311321", "331121", "312113", "312311", "332111",
    "314111", "221411", "431111", "111224", "111422", "121124", "121421", "141122", "141221", "112214",
    "112412", "122114", "122411", "142112", "142211", "241211", "221114", "413111", "241112", "134111",
    "111242", "121142", "121241", "114212", "124112", "124211", "411212", "421112", "421211", "212141",
    "214121", "412121", "111143", "111341", "131141", "114113", "114311", "411113", "411311", "113141",
    "114131", "311141", "411131", "211412", "211214", "211232",
)
START_B = 104
STOP = "2331112"
QUIET = 10


def values_of(text):
    values = [ord(char) - 32 for char in str(text)]
    if not values or any(not 0 <= value <= 94 for value in values):
        raise PlanningError("Invalid serial number.")
    return values


def checksum(values):
    return (START_B + sum(position * value for position, value in enumerate(values, 1))) % 103


def modules(text):
    values = values_of(text)
    widths = "".join(PATTERNS[value] for value in (START_B, *values, checksum(values))) + STOP
    return "".join(("1" if index % 2 == 0 else "0") * int(width) for index, width in enumerate(widths))


def bars(text):
    pattern = modules(text) + "0"
    found, start = [], None
    for x, bit in enumerate(pattern):
        if bit == "1" and start is None:
            start = x
        elif bit == "0" and start is not None:
            found.append((QUIET + start, x - start))
            start = None
    return {"bars": tuple(found), "width": len(pattern) - 1 + 2 * QUIET}
