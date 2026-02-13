import pandas as pd

def preprocess_csv(path):
    df = pd.read_csv(path)
    df.columns = [c.lower() for c in df.columns]
    df.to_csv(path, index=False)
    return path
