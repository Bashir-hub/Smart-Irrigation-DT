import numpy as np


def simulate_irrigation_zones(df, noise_level=0.03, random_seed=42):
    """
    Simulates multiple irrigation zones from a single soil moisture signal.

    Parameters:
        df (pd.DataFrame): Clean dataframe containing 'soil_moisture'
        noise_level (float): Max proportional deviation per zone (e.g. 0.03 = ±3%)
        random_seed (int): Seed for reproducibility

    Returns:
        pd.DataFrame: Dataframe with 4 zone moisture columns
    """

    # Fix randomness so results are reproducible (important for research)
    np.random.seed(random_seed)

    # Copy dataframe to avoid modifying original data
    df = df.copy()

    # Base soil moisture signal
    base_moisture = df['soil_moisture'].values

    # Generate small correlated noise for each zone
    for i in range(1, 5):
        noise = np.random.normal(
            loc=0.0,
            scale=noise_level,
            size=len(base_moisture)
        )

        # Apply noise proportionally
        df[f'zone_{i}_moisture'] = base_moisture * (1 + noise)

    # Drop original soil_moisture (no longer needed)
    df = df.drop(columns=['soil_moisture'])

    return df