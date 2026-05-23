# =========================
# LSTM MODEL ARCHITECTURE
# =========================

from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout
from tensorflow.keras.optimizers import Adam


def build_lstm_model(
    input_shape=(24, 7),
    output_dim=4,
    learning_rate=0.001
):
    """
    Builds an LSTM model for soil moisture prediction.

    Parameters:
    -----------
    input_shape : tuple
        (timesteps, features) → (24, 7)

    output_dim : int
        Number of soil zones to predict (4)

    learning_rate : float
        Optimizer learning rate

    Returns:
    --------
    model : keras.Model
        Compiled LSTM model
    """

    # Initialize a sequential neural network
    model = Sequential()

    # -------- LSTM Layer 1 --------
    # Learns temporal patterns over 24 hours
    model.add(
        LSTM(
            units=64,                 # number of memory cells
            input_shape=input_shape,
            return_sequences=False    # last output only
        )
    )

    # Prevent overfitting
    model.add(Dropout(0.2))

    # -------- Output Layer --------
    # One neuron per irrigation zone
    model.add(
        Dense(
            units=output_dim,
            activation='linear'       # regression output
        )
    )

    # Compile the model
    model.compile(
        optimizer=Adam(learning_rate=learning_rate),
        loss='mse',                   # Mean Squared Error
        metrics=['mae']               # Mean Absolute Error
    )

    return model