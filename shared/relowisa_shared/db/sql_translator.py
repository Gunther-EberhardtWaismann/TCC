import re
from functools import lru_cache
from types import MappingProxyType

from .config import NOCASE
from .ddl_translator import column_definition, create_table
from .sql_lexer import close_paren, literal, mask, rewrite_calls, split_top, unmask

RESERVED = ("key", "groups", "rows", "trigger", "usage")


ALIAS_RESERVED = frozenset("""accessible add all alter analyze and as asc asensitive before between bigint binary blob both by
call cascade case change char character check collate column condition constraint continue convert create cross cube
cume_dist current_date current_time current_timestamp current_user cursor database databases day_hour day_microsecond
day_minute day_second dec decimal declare default delayed delete dense_rank desc describe deterministic distinct
distinctrow div double drop dual each else elseif empty enclosed escaped except exists exit explain false fetch
first_value float float4 float8 for force foreign from fulltext function generated get grant group grouping groups
having high_priority hour_microsecond hour_minute hour_second if ignore in index infile inner inout insensitive insert int
int1 int2 int3 int4 int8 integer intersect interval into is iterate join json_table key keys kill lag last_value lateral
lead leading leave left like limit linear lines load localtime localtimestamp lock long longblob longtext loop
low_priority match maxvalue mediumblob mediumint mediumtext middleint minute_microsecond minute_second mod modifies
natural not no_write_to_binlog nth_value ntile null numeric of on optimize option optionally or order out outer outfile
over partition percent_rank precision primary procedure purge range rank read reads read_write real recursive references
regexp release rename repeat replace require resignal restrict return revoke right rlike row rows row_number schema
schemas second_microsecond select sensitive separator set show signal smallint spatial specific sql sqlexception
sqlstate sqlwarning ssl starting stored straight_join system table terminated then tinyblob tinyint tinytext to trailing
trigger true undo union unique unlock unsigned update usage use using utc_date utc_time utc_timestamp values varbinary
varchar varcharacter varying virtual when where while window with write xor year_month zerofill""".split())


CONVERTED = "CONVERT(%s USING utf8mb4)"


SQLITE_MASTER = ("(SELECT CONVERT('table' USING utf8mb4) AS type, {tn} AS name, {tn} AS tbl_name, "
                 "0 AS rootpage, NULL AS \"sql\" FROM information_schema.tables WHERE table_schema = DATABASE() "
                 "AND table_type = 'BASE TABLE' "
                 "UNION ALL SELECT DISTINCT 'index', {ix}, {tn}, 0, NULL FROM information_schema.statistics "
                 "WHERE table_schema = DATABASE() AND index_name <> 'PRIMARY' "
                 "UNION ALL SELECT 'view', {tn}, {tn}, 0, NULL FROM information_schema.views "
                 "WHERE table_schema = DATABASE())").format(tn=CONVERTED % "table_name", ix=CONVERTED % "index_name")


STRFTIME = MappingProxyType({"%Y": "%Y", "%m": "%m", "%d": "%d", "%H": "%H", "%M": "%i", "%S": "%s", "%j": "%j", "%w": "%w",
             "%W": "%u", "%%": "%%", "%f": "%s.%f"})


def mysql_format(fmt):
    return re.sub(r"%.", lambda m: STRFTIME.get(m.group(0), m.group(0)), fmt)


@lru_cache(maxsize=4096)
def translate(sql, has_params=True):
    masked, lit = mask(sql)
    upper = masked.lstrip().upper()
    pre = []

    def new_lit(text):
        lit.append("'" + text.replace("'", "''") + "'")
        return "\x00%d\x00" % (len(lit) - 1)

    def dt(args, kind):
        first = literal(lit, args[0]) if args else None
        mods = [literal(lit, a) for a in args[1:]]
        if first is None:
            if kind == "date" and len(args) == 1:
                return "DATE_FORMAT(%s, %s)" % (args[0], new_lit("%Y-%m-%d"))
            return None
        if first.lower() != "now":
            return None
        local = "localtime" in [(m or "").lower() for m in mods]
        base = "NOW()" if local else "UTC_TIMESTAMP()"
        for mod in mods:
            mm = re.fullmatch(r"\s*([+-]?\d+)\s+(day|days|hour|hours|minute|minutes|month|months|year|years)\s*",
                              mod or "", re.I)
            if mm:
                unit = mm.group(2).upper().rstrip("S")
                base = "(%s + INTERVAL %s %s)" % (base, int(mm.group(1)), unit)
        fmt = "%Y-%m-%d %H:%i:%s" if kind == "datetime" else "%Y-%m-%d"
        return "DATE_FORMAT(%s, %s)" % (base, new_lit(fmt))

    masked = rewrite_calls(masked, "datetime", lambda a: dt(a, "datetime"))
    masked = rewrite_calls(masked, "date", lambda a: dt(a, "date"))

    def strftime(args):
        fmt = literal(lit, args[0]) if args else None
        if fmt is None or len(args) < 2:
            return None
        inner = dt(args[1:], "datetime") if literal(lit, args[1]) == "now" else args[1].strip()
        return "DATE_FORMAT(%s, %s)" % (inner, new_lit(mysql_format(fmt)))

    masked = rewrite_calls(masked, "strftime", strftime)

    def maxmin(name):
        def fn(args):
            if len(args) < 2:
                return None
            return "%s(%s)" % ("GREATEST" if name == "max" else "LEAST", ",".join(args))
        return fn

    masked = rewrite_calls(masked, "max", maxmin("max"))
    masked = rewrite_calls(masked, "min", maxmin("min"))

    def group_concat(args):
        if len(args) != 2:
            return None
        return "GROUP_CONCAT(%s SEPARATOR %s)" % (args[0], args[1].strip())

    masked = rewrite_calls(masked, "group_concat", group_concat)
    masked = re.sub(r"\bAS\s+(INTEGER|INT)\s*\)", "AS SIGNED)", masked, flags=re.I)
    masked = re.sub(r"\bAS\s+(REAL|FLOAT|NUMERIC|DOUBLE)\s*\)", "AS DOUBLE)", masked, flags=re.I)
    masked = re.sub(r"\bAS\s+TEXT\s*\)", "AS CHAR)", masked, flags=re.I)
    masked = re.sub(r"\bCOLLATE\s+NOCASE\b", "COLLATE " + NOCASE, masked, flags=re.I)
    masked = re.sub(r"\bLIKE\s+(\?|\x00\d+\x00)(?!\s*COLLATE)", r"LIKE \1 COLLATE " + NOCASE, masked, flags=re.I)
    masked = re.sub(r"\bGLOB\s+", "LIKE BINARY ", masked, flags=re.I)
    masked = re.sub(r"\brandom\s*\(\s*\)", "RAND()", masked, flags=re.I)
    masked = re.sub(r"\blast_insert_rowid\s*\(\s*\)", "LAST_INSERT_ID()", masked, flags=re.I)
    masked = re.sub(r"\bIFNULL\b", "IFNULL", masked, flags=re.I)
    masked = re.sub(r"\bsqlite_master\b|\bsqlite_schema\b", SQLITE_MASTER + " AS sqlite_master", masked, flags=re.I)

    masked = re.sub(r"^\s*INSERT\s+OR\s+REPLACE\b", "REPLACE", masked, flags=re.I)
    masked = re.sub(r"^\s*INSERT\s+OR\s+IGNORE\b", "INSERT IGNORE", masked, flags=re.I)
    masked = re.sub(r"^\s*REPLACE\s+INTO\b", "REPLACE INTO", masked, flags=re.I)
    masked = re.sub(r"\bDEFAULT\s+VALUES\b", "() VALUES ()", masked, flags=re.I)
    if re.search(r"\bON\s+CONFLICT\b[^)]*\)?\s*DO\s+NOTHING", masked, re.I):
        masked = re.sub(r"\s*\bON\s+CONFLICT\b(\s*\([^)]*\))?\s*DO\s+NOTHING", "", masked, flags=re.I)
        masked = re.sub(r"^\s*INSERT\b", "INSERT IGNORE", masked, flags=re.I)
    masked = re.sub(r"\bON\s+CONFLICT\s*(\([^)]*\))?\s*DO\s+UPDATE\s+SET\b", "ON DUPLICATE KEY UPDATE", masked,
                    flags=re.I)
    masked = re.sub(r"\bexcluded\.(\w+)", r"VALUES(\1)", masked, flags=re.I)

    if upper.startswith("CREATE TABLE") or upper.startswith("CREATE TEMP"):
        masked = create_table(masked, lit)
    elif re.match(r"^\s*CREATE\s+(UNIQUE\s+)?INDEX", masked, re.I):
        masked = re.sub(r"\bIF\s+NOT\s+EXISTS\s+", "", masked, count=1, flags=re.I)
        masked = re.sub(r"\)\s*WHERE\b.*$", ")", masked, flags=re.I | re.S)
        im = re.match(r"^(.*?\bON\s+\S+?\s*)\((.*)\)\s*$", masked, re.S)
        if im:
            cols = [("(%s)" % c.strip()) if "(" in c else c.strip() for c in split_top(im.group(2))]
            masked = "%s(%s)" % (im.group(1), ", ".join(cols))
    elif re.match(r"^\s*DROP\s+INDEX", masked, re.I):
        masked = drop_index(masked)
    elif re.match(r"^\s*ALTER\s+TABLE\s+\S+\s+ADD\s+(COLUMN\s+)?", masked, re.I):
        m = re.match(r"^(\s*ALTER\s+TABLE\s+\S+\s+ADD\s+(?:COLUMN\s+)?)(.*)$", masked, re.I | re.S)
        masked = m.group(1) + column_definition(m.group(2), keyed=set(), lit=lit)[0]

    masked = alias_derived(masked)
    masked = quote_reserved(masked)
    if has_params:
        masked = masked.replace("%", "%%").replace("?", "%s")
        lit = [x.replace("%", "%%") for x in lit]
    out = unmask(masked, lit)
    return tuple(pre + [out])


NOT_ALIAS = frozenset({"where", "group", "order", "limit", "union", "join", "inner", "left", "right", "cross", "on", "having",
              "window", "except", "intersect", "natural", "full", "outer", "using"})


def alias_derived(masked):
    pos, n = 0, 0
    pattern = re.compile(r"\b(FROM|JOIN)\s*\(\s*(?=SELECT\b|WITH\b|\()", re.I)
    while True:
        m = pattern.search(masked, pos)
        if not m:
            return masked
        open_at = masked.index("(", m.start())
        close_at = close_paren(masked, open_at)
        if close_at < 0:
            return masked
        after = masked[close_at + 1:]
        word = re.match(r"\s*([A-Za-z_]\w*|\x00\d+\x00)?", after).group(1)
        if word is None or word.lower() in NOT_ALIAS:
            n += 1
            alias = " AS _sub%d" % n
            masked = masked[:close_at + 1] + alias + after
        pos = open_at + 1


def quote_reserved(masked):
    masked = re.sub(r'(?<![\w"])(%s)(?![\w"(])' % "|".join(RESERVED), r'"\1"', masked)
    return re.sub(r"\b(AS\s+)([A-Za-z_]+)\b(?!\s*\()",
                  lambda m: m.group(1) + ('"%s"' % m.group(2) if m.group(2).lower() in ALIAS_RESERVED
                                          and m.group(2).islower() else m.group(2)), masked)


def drop_index(masked):
    m = re.match(r"^\s*DROP\s+INDEX\s+(IF\s+EXISTS\s+)?(\S+)\s*$", masked, re.I)
    if not m:
        return masked
    return "DROP INDEX %s" % m.group(2)
