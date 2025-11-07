import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder, MinMaxScaler
from sklearn.model_selection import train_test_split
import keras
import tensorflow as tf
import joblib
import os

# --- Configuration ---
DATA_PATH = 'data/cricket_data.csv'
MODEL_DIR = 'models'
MODEL_PATH = os.path.join(MODEL_DIR, 'cricket_model.keras')
PREPROCESS_PATH = os.path.join(MODEL_DIR, 'preprocess.pkl')

# --- Ensure directories exist ---
os.makedirs(MODEL_DIR, exist_ok=True)

# --- 1. Load Data ---
print(f"Loading data from {DATA_PATH}...")
try:
    df = pd.read_csv(DATA_PATH)
except FileNotFoundError:
    print(f"\n[ERROR] Data file not found at '{DATA_PATH}'.")
    print("Please ensure the CSV file is in the correct location and run the script again.")
    exit()

# --- 2. Preprocess Data ---
print("Preprocessing data...")
# Drop unnecessary columns
df = df.drop(['date', 'mid', 'batsman', 'bowler', 'striker', 'non-striker'], axis=1)

# Define categorical and numerical features
CATEGORICAL_FEATURES = ['venue', 'bat_team', 'bowl_team']
NUMERICAL_FEATURES = ['runs', 'wickets', 'overs', 'runs_last_5', 'wickets_last_5']
TARGET_COLUMN = 'total'

# Encode categorical features
encoders = {col: LabelEncoder() for col in CATEGORICAL_FEATURES}
for col in CATEGORICAL_FEATURES:
    df[col] = encoders[col].fit_transform(df[col])

# --- 3. Prepare for Training ---
print("Splitting data and scaling features...")
X = df[CATEGORICAL_FEATURES + NUMERICAL_FEATURES]
y = df[TARGET_COLUMN]

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Scale numerical features
scaler = MinMaxScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# --- 4. Build and Train the Model ---
print("Building and training the Keras model...")
model = keras.Sequential([
    keras.layers.Input(shape=(X_train_scaled.shape[1],)),
    keras.layers.Dense(512, activation='relu'),
    keras.layers.Dense(256, activation='relu'),
    keras.layers.Dense(128, activation='relu'),
    keras.layers.Dense(64, activation='relu'),
    keras.layers.Dense(1, activation='linear')
])

model.compile(optimizer='adam', loss='mean_squared_error', metrics=['mean_absolute_error'])

# Set up early stopping
early_stopping = keras.callbacks.EarlyStopping(monitor='val_loss', patience=10, restore_best_weights=True)

# Train the model
history = model.fit(
    X_train_scaled,
    y_train,
    epochs=100,
    batch_size=64,
    validation_split=0.2,
    callbacks=[early_stopping],
    verbose=1
)

# --- 5. Evaluate the Model ---
print("\nEvaluating model performance...")
loss, mae = model.evaluate(X_test_scaled, y_test, verbose=0)
print(f"Test Set Mean Absolute Error: {mae:.2f}")

# --- 6. Save Artifacts ---
print(f"Saving model to {MODEL_PATH}...")
model.save(MODEL_PATH)

print(f"Saving preprocessors to {PREPROCESS_PATH}...")
preprocessor_bundle = {
    'scaler': scaler,
    'encoders': encoders
}
joblib.dump(preprocessor_bundle, PREPROCESS_PATH)

print("\nTraining complete. Model and preprocessors saved successfully!")
