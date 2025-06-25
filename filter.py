import ollama
import pandas as pd
import numpy as np
from tqdm import tqdm  # For loading bar

# Initialize Ollama client
client = ollama.Client()
model = "gemma3:4b"

# Load the data
df = pd.read_csv("amazon_reviews.csv")

# Initialize progress bar
progress_bar = tqdm(total=len(df), desc="Processing reviews", unit="review")

# Process each review
for index, row in df.iterrows():
    if pd.isna(row['body']):
        progress_bar.update(1)  # Update progress bar
        continue
    
    prompt = f"""
    This is a review about a product, but the review is too long and contains banned words.
    Your job is to reword the review to make it shorter and change every word from amazon to turbo survival to match the product page.
    The review can only be max 2-3 short sentences and dont start with phrases like: "this device", "this charger", "this product", "this portable charher". 
    Return only the newly created review

    This is the review you need to modify:
    {row['body']}
    """

    try:
        response = client.generate(
            model=model,
            prompt=prompt,
            options={"temperature": 0.1},
            think=False
        )
        
        # Update the DataFrame with the new review
        df.at[index, 'body'] = response["response"]
        
        # Print original and new review
        print("\n" + "="*50)
        print("ORIGINAL:")
        print(row['body'])
        print("\nREWRITTEN:")
        print(response["response"])
        print("="*50 + "\n")
        
    except Exception as e:
        print(f"Error processing review {index}: {str(e)}")
        df.at[index, 'body'] = row['body']  # Keep original if error occurs
    
    progress_bar.update(1)  # Update progress bar
    # Remove the input() if you want it to run automatically
    # a = input()

# Close progress bar
progress_bar.close()

# Save the updated DataFrame
df.to_csv("amazon_reviews_rewritten.csv", index=False)
print("All reviews processed and saved to amazon_reviews_rewritten.csv")