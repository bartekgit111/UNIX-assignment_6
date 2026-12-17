import pandas as pd
from sklearn.model_selection import train_test_split

df = pd.read_csv("data/raw/auto_mpg.csv")

# Fill missing horsepower with the median value
df["horsepower"] = df["horsepower"].fillna(df["horsepower"].median())

df = df.drop(columns=["name"])

df = pd.get_dummies(df, columns=["origin"], dtype=int)

train, test = train_test_split(df, test_size=0.2, random_state=42)

train.to_csv("data/processed/train.csv", index=False)
test.to_csv("data/processed/test.csv", index=False)

print("Train rows:", len(train))
print("Test rows:", len(test))
