import ollama
import pandas as pd
import numpy as np
from tqdm import tqdm


df_reviews = pd.read_csv("amazon_reviews_rewritten.csv")
df_names = pd.read_csv("random_names.csv")

df_reviews = df_reviews.rename(columns={
    'rating': 'rating',
    'date': 'created_at',
    'body': 'body',
    'images': 'photo_url'
})

df_reviews["verified_purchase"] = "True"
df_reviews['product_handle'] = "solar-powerbank"
df_reviews['email'] = ""



for index, row in df_reviews.iterrows():
    df_reviews.at[index, "author"] = df_names.iloc[index]["author"]
    photos = df_reviews.at[index, "photo_url"][2:-2]
    df_reviews.at[index, "photo_url"] = photos


df_reviews.to_csv("amazon_reviews_final.csv", index=False)
