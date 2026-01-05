import pandas as pd

df = pd.read_csv(r"C:/Users/cuiru/Desktop/project_root_2/app/data/raw/infra_v0.2.csv", encoding="utf-8-sig")
print(df["category"].unique())
