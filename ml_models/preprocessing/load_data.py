import pandas as pd

def load_dataset(path):

    df = pd.read_csv(path)

    # convert time
    df['time'] = pd.to_datetime(df['time'], format='%Y%m%dT%H')

    # remove unwanted columns
    df = df.drop(columns=['system:index', '.geo'], errors='ignore')

    df = df.sort_values('time')

    return df