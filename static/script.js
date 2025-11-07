document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('prediction-form');
    const predictBtn = document.querySelector('.predict-btn');
    const predictionResult = document.getElementById('prediction-result');
    const errorMessage = document.getElementById('error-message');
    const predictedScore = document.getElementById('predicted-score');
    const errorText = document.getElementById('error-text');

    const showError = (message) => {
        predictionResult.style.display = 'none';
        errorText.textContent = message;
        errorMessage.style.display = 'block';
    };

    const hideError = () => { errorMessage.style.display = 'none'; };

    const showPrediction = (score) => {
        hideError();
        predictedScore.textContent = Math.round(score);
        predictionResult.style.display = 'block';
    };

    const setLoadingState = (isLoading) => {
        predictBtn.classList.toggle('loading', isLoading);
        predictBtn.textContent = isLoading ? 'Predicting...' : 'Predict Score';
        predictBtn.disabled = isLoading;
    };

    const validateForm = () => {
        hideError();
        let isValid = true;
        const requiredFields = form.querySelectorAll('[required]');
        requiredFields.forEach(field => {
            const isFieldValid = field.value.trim() !== '';
            field.style.borderColor = isFieldValid ? 'rgba(255, 255, 255, 0.15)' : '#ff5252';
            if (!isFieldValid) isValid = false;
        });

        const overs = document.getElementById('overs');
        const wickets = document.getElementById('wickets');
        const wicketsLast5 = document.getElementById('wickets_last_5');

        const validationRules = [
            { condition: overs.value < 0.1 || overs.value > 20, message: 'Overs must be between 0.1 and 20', field: overs },
            { condition: wickets.value < 0 || wickets.value > 10, message: 'Wickets must be between 0 and 10', field: wickets },
            { condition: wicketsLast5.value < 0 || wicketsLast5.value > 10, message: 'Wickets in last 5 overs must be between 0 and 10', field: wicketsLast5 },
            { condition: parseInt(wicketsLast5.value) > parseInt(wickets.value), message: 'Wickets in last 5 overs cannot exceed total wickets.', field: wicketsLast5, secondaryField: wickets }
        ];

        for (const rule of validationRules) {
            if (rule.condition) {
                showError(rule.message);
                rule.field.style.borderColor = '#ff5252';
                if (rule.secondaryField) rule.secondaryField.style.borderColor = '#ff5252';
                return false;
            }
        }

        if (!isValid) showError('Please fill in all required fields correctly');
        return isValid;
    };

    const addInputEventListeners = (elements, isNumeric) => {
        elements.forEach(element => {
            element.addEventListener(isNumeric ? 'input' : 'change', () => {
                element.style.borderColor = 'rgba(255, 255, 255, 0.15)';
                if (isNumeric) {
                    if (element.value < 0) element.value = 0;
                    if (element.id === 'overs' && element.value > 20) element.value = 20;
                    if ((element.id === 'wickets' || element.id === 'wickets_last_5') && element.value > 10) element.value = 10;
                }
            });
            element.addEventListener('focus', () => { element.style.borderColor = '#4a9eff'; });
            element.addEventListener('blur', () => {
                if (element.value.trim()) element.style.borderColor = 'rgba(255, 255, 255, 0.15)';
            });
        });
    };

    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        if (!validateForm()) return;
        setLoadingState(true);
        try {
            const response = await fetch('/', { method: 'POST', body: new FormData(form) });
            const data = await response.json();
            if (data.status === 'success') showPrediction(data.prediction);
            else showError(data.message || 'An error occurred during prediction');
        } catch (error) {
            console.error('Error:', error);
            showError('Network error. Please check your connection.');
        } finally {
            setLoadingState(false);
        }
    });

    addInputEventListeners(document.querySelectorAll('input[type="number"]'), true);
    addInputEventListeners(document.querySelectorAll('select'), false);
});

