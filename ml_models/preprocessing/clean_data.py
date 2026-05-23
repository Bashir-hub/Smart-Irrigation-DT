def clean_dataset(df):
    """
    Cleans raw NASA / ERA5 soil-climate data and standardizes column names
    for LSTM and RL models.
    """

    # 1. Drop unnecessary metadata columns
    drop_cols = ['.geo', 'system:index']
    df = df.drop(columns=[c for c in drop_cols if c in df.columns])

    # 2. Rename dataset columns to project-standard names
    df = df.rename(columns={
        'temperature': 'air_temperature',
        'relative_humidity': 'humidity',
        'dewpoint': 'dew_point'
    })

    # 3. Verify required columns exist
    required_columns = [
        'air_temperature',
        'humidity',
        'soil_moisture',
        'dew_point',
        'time'
    ]

    for col in required_columns:
        if col not in df.columns:
            raise ValueError(f"Required column missing: {col}")

    # 4. Convert numerical columns to float
    for col in ['air_temperature', 'humidity', 'soil_moisture', 'dew_point']:
        df[col] = df[col].astype(float)

    # 5. Sort by time (CRITICAL for LSTM)
    df = df.sort_values('time').reset_index(drop=True)

    # 6. Drop missing values
    df = df.dropna()

    return df