import decimal


class Row(tuple):

    def __new__(cls, names, values):
        obj = tuple.__new__(cls, values)
        obj._names = names
        return obj

    def keys(self):
        return list(self._names)

    def __getitem__(self, key):
        if isinstance(key, str):
            try:
                return tuple.__getitem__(self, self._names.index(key))
            except ValueError:
                low = key.lower()
                for i, n in enumerate(self._names):
                    if n.lower() == low:
                        return tuple.__getitem__(self, i)
                raise IndexError("No item with that key")
        return tuple.__getitem__(self, key)

    def __hash__(self):
        return tuple.__hash__(self)

    def __eq__(self, other):
        if isinstance(other, Row):
            return tuple.__eq__(self, other) and self._names == other._names
        return tuple.__eq__(self, other)

    def __ne__(self, other):
        return not self.__eq__(other)


def plain(value):
    if isinstance(value, decimal.Decimal):
        if value == value.to_integral_value():
            return int(value)
        return float(value)
    if isinstance(value, bytearray):
        return bytes(value)
    return value
