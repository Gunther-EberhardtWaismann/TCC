import re
from types import MappingProxyType

from ..domain.master_rules import cycle_time_of

CYCLE_ALIASES = MappingProxyType({"material": "material", "matnr": "material", "codigo": "material",
                                  "código": "material", "tc": "tc", "tempo de ciclo": "tc", "tempo_ciclo": "tc",
                                  "cycle time": "tc", "cycle_time": "tc", "mae": "mae", "maquina": "mae",
                                  "máquina": "mae", "machine": "mae", "maschine": "mae", "máquina (mae)": "mae",
                                  "machine (mae)": "mae"})
WHOLE = re.compile(r"^(\d+)\.0+$")


def blank(value):
    return value is None or str(value) == "nan"


def machine_code(value):
    text = "" if blank(value) else str(value).strip().upper()
    whole = WHOLE.match(text)
    return whole.group(1) if whole else text


def read_cycle_times(frame):
    frame.columns = [CYCLE_ALIASES.get(str(c).strip().lower(), str(c).strip().lower()) for c in frame.columns]
    if "material" not in frame.columns or "tc" not in frame.columns:
        raise ValueError("The sheet needs the columns 'Material' and 'TC'.")
    machines = list(frame["mae"]) if "mae" in frame.columns else [None] * len(frame)
    values, invalid, per_machine = {}, [], {}
    for line, (code, tc, mae) in enumerate(zip(frame["material"], frame["tc"], machines), start=2):
        code = "" if blank(code) else str(code).strip().upper()
        if not code:
            continue
        text = "" if blank(tc) else str(tc).strip().replace(",", ".")
        number = cycle_time_of(text)
        if number <= 0:
            invalid.append(f"{code} (line {line}): TC '{text}' is not a positive number")
            continue
        mae = machine_code(mae)
        if mae:
            per_machine[(code, mae)] = number
        else:
            values[code] = number
    return values, invalid, per_machine
