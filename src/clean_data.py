import pandas as pd

df = pd.read_csv("data/raw/auto_mpg.csv")
print("Rows before:", len(df))
print("Missing horsepower:", df["horsepower"].isna().sum())

df = df.dropna(subset=["horsepower"])
print("Rows after:", len(df))

df.to_csv("data/raw/auto_mpg.csv", index=False)
