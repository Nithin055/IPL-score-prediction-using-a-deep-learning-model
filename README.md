# IPL Score Predictor

A web application that predicts the final score of an IPL (Indian Premier League) cricket match using a deep learning model. The application provides real-time score predictions based on the current match state.

## Features

-   **Real-time Score Prediction**: Get instant predictions based on the current match state.
-   **Deep Learning Model**: Powered by a Keras/TensorFlow neural network for high accuracy.
-   **Modern UI**: A clean, dark-themed, and responsive interface built with Flask.
-   **Dynamic & Safe**: Dropdown options are loaded directly from the model's encoders to prevent input errors.
-   **Complete Workflow**: Includes the script to train the model from scratch.

## How It Works

1.  **Data Preprocessing**: The `train_model.py` script loads the `cricket_data.csv` dataset, cleans it, and encodes categorical features (venue, teams) into numerical formats.
2.  **Model Training**: A Sequential neural network is built using Keras. It's trained on the preprocessed data to learn the relationship between in-match statistics and the final score.
3.  **Artifacts Saved**: The trained model (`cricket_model.keras`) and the data preprocessors (`preprocess.pkl`) are saved to the `models/` directory.
4.  **Prediction Serving**: The Flask application (`app.py`) loads these saved artifacts. When a user submits a prediction request, the app preprocesses the input, feeds it to the model, and returns the predicted final score.

## Technology Stack

-   **Backend**: Flask
-   **Machine Learning**: TensorFlow, Keras, Scikit-learn
-   **Data Handling**: Pandas, NumPy
-   **Frontend**: HTML, CSS, JavaScript
-   **Deployment**: Local Flask development server

## Project Structure

```
IPL-score-prediction/
├── app.py                # Main Flask application
├── train_model.py        # Script to train the prediction model
├── requirements.txt      # Python dependencies
├── README.md             # This file
|
├── data/
│   └── cricket_data.csv  # (Required for training) IPL match dataset
|
├── models/
│   ├── cricket_model.keras # The trained Keras model
│   └── preprocess.pkl      # The saved data preprocessors
|
├── static/
│   ├── style.css         # Application styles
│   └── script.js         # Frontend logic
|
└── templates/
    └── index.html        # Main HTML template
```

## Getting Started

### Prerequisites

-   Python 3.8+
-   pip (Python package manager)

### Installation & Usage

1.  **Clone the repository**

2.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Run the application**:
    To start the web server, run:
    ```bash
    python app.py
    ```
    The application will be available at `http://localhost:5050`.

### (Optional) Retraining the Model

If you want to retrain the model with new or different data:

1.  **Place your dataset** in `data/cricket_data.csv`.

2.  **Run the training script**:
    ```bash
    python train_model.py
    ```
    This will overwrite the existing model and preprocessor files in the `models/` directory.

## Acknowledgments

-   This project was developed as a demonstration of integrating a deep learning model with a web application.
-   Inspiration from the vibrant cricket community.
