from .stock_rules import is_free


class WarehouseStock:

    def __init__(self, rows):
        found = {}
        for material, location, kind, position, category, quantity in rows:
            found.setdefault(material, []).append((location or "", kind or "", position or "", category or "",
                                                   float(quantity or 0)))
        self.by_material = {material: tuple(entries) for material, entries in found.items()}

    def materials(self):
        return tuple(self.by_material)

    def entries(self, material):
        return self.by_material.get(material, ())

    def total(self, material, location=None, types=None, position=None, counted=True):
        amount = 0.0
        for place, kind, bin_code, category, quantity in self.entries(material):
            if counted and not is_free(category):
                continue
            if (location and place != location) or (types and kind not in types) or (position and bin_code != position):
                continue
            amount += quantity
        return amount

    def positions(self, material, positions, counted=True):
        return sum(quantity for _place, _kind, bin_code, category, quantity in self.entries(material)
                   if bin_code in positions and not (counted and not is_free(category)))

    def has_position(self, material, positions):
        return any(bin_code in positions for _place, _kind, bin_code, _category, _quantity in self.entries(material))
