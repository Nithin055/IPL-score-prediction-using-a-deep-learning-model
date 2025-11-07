from flask import Flask, request, render_template, jsonify
import joblib
import numpy as np
from keras.models import load_model

app = Flask(__name__)

# Load the model and consolidated preprocessors
try:
    model = load_model('models/cricket_model.keras')
    preprocess = joblib.load('models/preprocess.pkl')
    scaler = preprocess['scaler']
    venue_encoder = preprocess['encoders']['venue']
    batting_team_encoder = preprocess['encoders']['batting_team']
    bowling_team_encoder = preprocess['encoders']['bowling_team']
    print("Model and preprocessors loaded successfully!")
except Exception as e:
    print(f"Error loading model: {e}")
    model = None


@app.route('/', methods=['GET', 'POST'])
def predict():
    if request.method == 'GET':
        # Get lists for dropdowns from encoders
        venue_list = sorted(venue_encoder.classes_)
        batting_team_list = sorted(batting_team_encoder.classes_)
        bowling_team_list = sorted(bowling_team_encoder.classes_)
        return render_template('index.html', 
                               venue_list=venue_list, 
                               batting_team_list=batting_team_list, 
                               bowling_team_list=bowling_team_list)
    
    # Handle POST request
    if model is None:
        return jsonify({
            'status': 'error',
            'message': 'Model not loaded. Please check if model files exist.'
        }), 500
    
    try:
        # Get form data
        venue = request.form.get('venue')
        bat_team = request.form.get('bat_team')
        bowl_team = request.form.get('bowl_team')
        runs = int(request.form.get('runs', 0))
        wickets = int(request.form.get('wickets', 0))
        overs = float(request.form.get('overs', 0))
        runs_last_5 = int(request.form.get('runs_last_5', 0))
        wickets_last_5 = int(request.form.get('wickets_last_5', 0))

        # Validation
        if not all([venue, bat_team, bowl_team]):
            return jsonify({
                'status': 'error',
                'message': 'Please select venue, batting team, and bowling team.'
            }), 400
        
        if bat_team == bowl_team:
            return jsonify({
                'status': 'error',
                'message': 'Batting team and bowling team cannot be the same.'
            }), 400
        
        if overs < 0.1 or overs > 20:
            return jsonify({
                'status': 'error',
                'message': 'Overs must be between 0.1 and 20.'
            }), 400
        
        if wickets < 0 or wickets > 10:
            return jsonify({
                'status': 'error',
                'message': 'Wickets must be between 0 and 10.'
            }), 400

        if wickets_last_5 > wickets:
            return jsonify({
                'status': 'error',
                'message': 'Wickets in last 5 overs cannot exceed total wickets.'
            }), 400

        # Check if teams and venue are in the encoder classes
        try:
            venue_encoded = venue_encoder.transform([venue])[0]
        except ValueError:
            return jsonify({
                'status': 'error',
                'message': f'Venue "{venue}" not recognized by the model.'
            }), 400
        
        try:
            bat_team_encoded = batting_team_encoder.transform([bat_team])[0]
        except ValueError:
            return jsonify({
                'status': 'error',
                'message': f'Batting team "{bat_team}" not recognized by the model.'
            }), 400
        
        try:
            bowl_team_encoded = bowling_team_encoder.transform([bowl_team])[0]
        except ValueError:
            return jsonify({
                'status': 'error',
                'message': f'Bowling team "{bowl_team}" not recognized by the model.'
            }), 400

        # Prepare input data
        input_data = np.array([[
            venue_encoded,
            bat_team_encoded,
            bowl_team_encoded,
            runs,
            wickets,
            overs,
            runs_last_5,
            wickets_last_5
        ]])

        # Scale the input
        input_data_scaled = scaler.transform(input_data)
        
        # Make prediction
        prediction = float(model.predict(input_data_scaled, verbose=0)[0, 0])
        
        # Ensure prediction is reasonable (between current runs and a maximum possible score)
        prediction = max(runs, min(prediction, 400))
        
        return jsonify({
            'status': 'success',
            'prediction': round(prediction)
        })
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': 'An unexpected error occurred. Please try again.'
        }), 500


# Health check endpoint
@app.route('/health')
def health_check():
    return jsonify({
        'status': 'healthy',
        'model_loaded': model is not None
    })

if __name__ == '__main__':
    print("Starting IPL Score Predictor...")
    print("Server will be available at: http://localhost:5050")
    app.run(host='0.0.0.0', port=5050, debug=True, threaded=True)
