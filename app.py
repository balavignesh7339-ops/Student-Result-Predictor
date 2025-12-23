import streamlit as st
import pandas as pd
from sklearn.tree import DecisionTreeClassifier
from sklearn.preprocessing import LabelEncoder

# --- PAGE CONFIGURATION ---
st.set_page_config(page_title="AI Exam Result Predictor", page_icon="🎓", layout="centered")

# --- CUSTOM CSS FOR DESIGN ---
st.markdown("""
    <style>
    .main {
        background: linear-gradient(135deg, #0f0c29, #302b63, #24243e);
    }
    div.stButton > button:first-child {
        background-color: #6c5ce7;
        color: white;
        width: 100%;
        border-radius: 10px;
        border: none;
        height: 3em;
        font-weight: bold;
        transition: 0.3s;
    }
    div.stButton > button:first-child:hover {
        background-color: #a29bfe;
        transform: scale(1.02);
    }
    .result-card {
        padding: 20px;
        border-radius: 15px;
        text-align: center;
        margin-top: 20px;
        border: 1px solid rgba(255,255,255,0.2);
    }
    .pass-text { color: #00b894; font-size: 30px; font-weight: bold; }
    .fail-text { color: #ff7675; font-size: 30px; font-weight: bold; }
    </style>
    """, unsafe_allow_html=True)

# --- ML MODEL PREPARATION ---
@st.cache_data # Cache the model so it doesn't retrain on every click
def train_model():
    data = {
        'Study_Time': ['Low', 'Medium', 'High', 'Low', 'High', 'Medium'],
        'Sleep_Hours': ['Less', 'Less', 'Enough', 'Enough', 'Less', 'Enough'],
        'Result': ['Fail', 'Pass', 'Pass', 'Fail', 'Pass', 'Pass']
    }
    df = pd.DataFrame(data)

    le_study = LabelEncoder().fit(['Low', 'Medium', 'High'])
    le_sleep = LabelEncoder().fit(['Less', 'Enough'])
    le_result = LabelEncoder().fit(['Fail', 'Pass'])

    df['Study_Time'] = le_study.transform(df['Study_Time'])
    df['Sleep_Hours'] = le_sleep.transform(df['Sleep_Hours'])
    df['Result'] = le_result.transform(df['Result'])

    X = df[['Study_Time', 'Sleep_Hours']]
    y = df['Result']
    model = DecisionTreeClassifier(criterion='entropy')
    model.fit(X, y)
    
    return model, le_study, le_sleep, le_result

model, le_study, le_sleep, le_result = train_model()

# --- APP UI ---
st.title("🎓 Student Exam Result Predictor")
st.markdown("Enter your daily habits below to see your predicted exam outcome.")

# Create a nice container for inputs
with st.container():
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📚 Study Habits")
        study_hrs = st.number_input("Study Hours per day", min_value=0.0, max_value=15.0, value=4.0, step=0.5)
        
    with col2:
        st.subheader("😴 Rest")
        sleep_hrs = st.number_input("Sleep Hours per night", min_value=0.0, max_value=12.0, value=7.0, step=0.5)

# Mapping logic (Numeric -> Categorical)
def categorize(study, sleep):
    # Study Mapping
    if study <= 2: s_cat = 'Low'
    elif study <= 5: s_cat = 'Medium'
    else: s_cat = 'High'
    
    # Sleep Mapping
    if sleep < 6.5: sl_cat = 'Less'
    else: sl_cat = 'Enough'
    
    return s_cat, sl_cat

# Prediction Logic
if st.button("Predict My Result"):
    s_cat, sl_cat = categorize(study_hrs, sleep_hrs)
    
    # Encode
    encoded_study = le_study.transform([s_cat])[0]
    encoded_sleep = le_sleep.transform([sl_cat])[0]
    
    # Predict
    prediction = model.predict([[encoded_study, encoded_sleep]])
    result_text = le_result.inverse_transform(prediction)[0]
    
    # Display UI Result
    st.markdown("---")
    if result_text == "Pass":
        st.balloons()
        st.markdown(f'<div class="result-card"><p>Predicted Outcome:</p><p class="pass-text">🎉 {result_text}!</p></div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="result-card"><p>Predicted Outcome:</p><p class="fail-text">❌ {result_text}</p><p>Try increasing study hours or sleep!</p></div>', unsafe_allow_html=True)

# Footer info
st.sidebar.info("This app uses a Decision Tree Classifier to predict results based on categorical patterns derived from your numeric input.")