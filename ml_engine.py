import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
import os

class StudentRiskPredictor:
    def __init__(self):
        self.model = None
        self.le_risk = LabelEncoder()
        self.is_trained = False
        
    def _generate_dummy_data(self):
        # Generate synthetic data to train the model
        # Features: Attendance (%), Backlogs, Behavior (1-10), Average GPA
        # Target: Risk (Low, Medium, High)
        
        data = []
        
        # High Risk Patterns
        for _ in range(50):
            att = np.random.randint(40, 65)
            back = np.random.randint(2, 6)
            beh = np.random.randint(1, 5)
            gpa = np.random.uniform(4.0, 6.0)
            data.append([att, back, beh, gpa, 'High'])
            
        # Medium Risk Patterns
        for _ in range(50):
            att = np.random.randint(65, 80)
            back = np.random.randint(0, 3)
            beh = np.random.randint(4, 7)
            gpa = np.random.uniform(5.5, 7.5)
            # Logic adjustment
            risk = 'Medium'
            if back == 0 and att > 75: risk = 'Low'
            if back > 2: risk = 'High'
            data.append([att, back, beh, gpa, risk])
            
        # Low Risk Patterns
        for _ in range(50):
            att = np.random.randint(80, 100)
            back = 0
            beh = np.random.randint(7, 10)
            gpa = np.random.uniform(7.5, 10.0)
            data.append([att, back, beh, gpa, 'Low'])
            
        df = pd.DataFrame(data, columns=['attendance', 'backlogs', 'behavior', 'gpa', 'risk'])
        return df

    def train(self):
        df = self._generate_dummy_data()
        X = df[['attendance', 'backlogs', 'behavior', 'gpa']]
        y = df['risk']
        
        self.model = RandomForestClassifier(n_estimators=100, random_state=42)
        self.model.fit(X, y)
        self.is_trained = True
        print("Model trained on dummy data.")

    def predict(self, attendance, backlogs, behavior, gpa):
        if not self.is_trained:
            self.train()
            
        # Prepare input
        input_data = pd.DataFrame([[attendance, backlogs, behavior, gpa]], 
                                  columns=['attendance', 'backlogs', 'behavior', 'gpa'])
        
        prediction = self.model.predict(input_data)[0]
        probs = self.model.predict_proba(input_data)[0]
        
        # Generate Reason
        reasons = []
        if attendance < 75:
            reasons.append("Low Attendance")
        if backlogs > 0:
            reasons.append(f"{backlogs} Backlogs")
        if behavior < 5:
            reasons.append("Low Behavior Score")
        if gpa < 6.0:
            reasons.append("Low GPA")
            
        reason_str = " + ".join(reasons) if reasons else "Good Performance"
        
        return prediction, reason_str

# Singleton instance
predictor = StudentRiskPredictor()
