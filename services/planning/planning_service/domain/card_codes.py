from types import MappingProxyType

from . import stock_flow
from .sequencing_rules import DEFAULT_STAGES, matches_process, normalize_text

TREATED_CODE = "BR2/K0A/PSA_K1A"
CODES = MappingProxyType({
    "cilindros": ("BR2/G0A/PSA_G5A", "BR2/G0A/PSA_G5B"),
    "carcacas": ("BR2/G0A/PSA_G2A", "BR2/G0A/PSA_G2A"),
    "placas": ("BR2/G0A/PSA_G4A", "BR2/G0A/PSA_G4A"),
    "discos": ("BR2/G0A/PSA_G3A", "BR2/G0A/PSA_G3B"),
})
MATERIAL_FAMILY = (
    ("discos", ("SWASH", "DISCO")),
    ("cilindros", ("CILINDR", "CYLINDER")),
    ("carcacas", ("CARCA", "HOUSING")),
    ("placas", ("PLACA", "PLATE")),
)
def stage_of(description, stages=DEFAULT_STAGES):
    text = normalize_text(description)
    if any(normalize_text(e) in text for e in stages.treated if e not in stages.machined):
        return "treated"
    if matches_process(description, ["pre_machined"], stages):
        return "pre_machined"
    return "finished"


def family_of(loop_description, material_description=""):
    family = stock_flow.family_of(loop_description)
    if family:
        return family
    text = normalize_text(material_description)
    for key, expressions in MATERIAL_FAMILY:
        if any(e in text for e in expressions):
            return key
    return None


def client_code(loop_description, material_description, stages=DEFAULT_STAGES):
    stage = stage_of(material_description, stages)
    if stage == "treated":
        return TREATED_CODE
    family = family_of(loop_description, material_description)
    if family not in CODES:
        return ""
    return CODES[family][0 if stage == "pre_machined" else 1]
