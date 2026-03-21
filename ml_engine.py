import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier


class StudentRiskPredictor:
    def __init__(self):
        self.model = None
        self.is_trained = False

    def _generate_dummy_data(self):
        data = []

        # HIGH RISK
        for _ in range(100):
            att = np.random.randint(40, 65)
            back = np.random.randint(2, 6)
            beh = np.random.randint(1, 5)
            gpa = np.random.randint(35, 60)
            data.append([att, back, beh, gpa, 'High'])

        # MEDIUM RISK
        for _ in range(100):
            att = np.random.randint(65, 80)
            back = np.random.randint(0, 3)
            beh = np.random.randint(4, 7)
            gpa = np.random.randint(55, 75)

            risk = 'Medium'
            if back == 0 and att > 78 and gpa > 70:
                risk = 'Low'
            if back >= 3:
                risk = 'High'

            data.append([att, back, beh, gpa, risk])

        # LOW RISK
        for _ in range(100):
            att = np.random.randint(80, 100)
            back = 0
            beh = np.random.randint(7, 10)
            gpa = np.random.randint(70, 100)
            data.append([att, back, beh, gpa, 'Low'])

        df = pd.DataFrame(
            data,
            columns=['attendance', 'backlogs', 'behavior', 'gpa', 'risk']
        )
        return df

    def train(self):
        df = self._generate_dummy_data()

        X = df[['attendance', 'backlogs', 'behavior', 'gpa']]
        y = df['risk']

        self.model = RandomForestClassifier(
            n_estimators=200,
            max_depth=6,
            random_state=42
        )
        self.model.fit(X, y)
        self.is_trained = True

    def predict(self, attendance, backlogs, behavior, gpa):
        if not self.is_trained:
            self.train()

        attendance = float(attendance)
        backlogs = int(backlogs)
        behavior = float(behavior)
        gpa = float(gpa)

        input_data = pd.DataFrame(
            [[attendance, backlogs, behavior, gpa]],
            columns=['attendance', 'backlogs', 'behavior', 'gpa']
        )

        # ML prediction (not used directly but kept)
        _ = self.model.predict(input_data)[0]

        # ===== ACADEMIC RULE CORRECTION =====
        if backlogs >= 3 or attendance < 50 or gpa < 50:
            prediction = "High"

        elif backlogs == 0 and attendance >= 75 and gpa >= 70 and behavior >= 6:
            prediction = "Low"

        else:
            prediction = "Medium"

        # ===== REASON =====
        reasons = []
        if attendance < 75:
            reasons.append("Low Attendance")
        if backlogs > 0:
            reasons.append(f"{backlogs} Backlogs")
        if behavior < 6:
            reasons.append("Low Behavior")
        if gpa < 60:
            reasons.append("Low GPA")

        reason_str = " + ".join(reasons) if reasons else "Good Performance"

        return prediction, reason_str


# Singleton instance
predictor = StudentRiskPredictor()
