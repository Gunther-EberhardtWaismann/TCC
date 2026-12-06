import pandas as pd

from .columns import column_index, days, numbers, texts

VALUE_COLUMNS = ("metadiaria", "meta", "pecas")


def long_layout(df, cols):
    value = next((cols[k] for k in VALUE_COLUMNS if k in cols), None)
    if value is None:
        raise ValueError("The sheet needs the column 'Meta diária'.")
    return pd.DataFrame({"process": texts(df[cols["processo"]]), "day": days(df[cols["data"]]),
                         "pieces": numbers(df[value])})


def wide_layout(df, cols):
    wide = df.copy()
    wide["_day"] = days(df[cols["data"]])
    wide = wide.drop(columns=[cols["data"]])
    long = wide.melt(id_vars="_day", var_name="process", value_name="pieces")
    long = long.rename(columns={"_day": "day"})
    long["pieces"] = numbers(long["pieces"])
    long["process"] = texts(long["process"])
    return long


def read_goals(df):
    cols = column_index(df)
    if "data" not in cols:
        raise ValueError("The sheet needs a column Data.")
    long = long_layout(df, cols) if "processo" in cols else wide_layout(df, cols)
    long = long.dropna(subset=["day", "pieces"])
    long = long[long["process"] != ""]
    if long.empty:
        raise ValueError("No goals found: the sheet needs rows with Data, Processo and Meta diária.")
    return long.groupby(["process", "day"], as_index=False)["pieces"].max()
