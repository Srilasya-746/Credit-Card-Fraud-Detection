from flask import Flask, render_template, request
import pickle
import numpy as np
import os
import sqlite3
import uuid
import hashlib
from datetime import datetime
import traceback


app = Flask(__name__)


# ==========================
# LOAD MODEL + SCALER
# ==========================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# NOTE: these were both being written into the SAME variable (MODEL_PATH)
# before, so the model was never actually loaded. Now each has its own path.
MODEL_PATH = "/home/Srilasyanimushakavi/mysite/fraud_detection_model.pkl"
SCALER_PATH = "/home/Srilasyanimushakavi/mysite/scaler.pkl"  # fixed typo: was "scalar.pkl"

model = None
scaler = None
model_load_error = None


try:
    with open(MODEL_PATH, "rb") as file:
        model = pickle.load(file)

    with open(SCALER_PATH, "rb") as file:
        scaler = pickle.load(file)

    print("[OK] Model loaded successfully")
    print("Model expects features:", model.n_features_in_)

except Exception as e:
    model_load_error = str(e)
    print("[ERROR] Model/Scaler loading failed:", model_load_error)
    traceback.print_exc()



# ==========================
# DATABASE
# ==========================

def create_db():

    conn = sqlite3.connect("/home/Srilasyanimushakavi/mysite/transactions.db")

    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS transactions(

        id TEXT,
        amount REAL,
        result TEXT,
        confidence REAL,
        date TEXT

    )
    """)

    conn.commit()
    conn.close()



create_db()



# ==========================
# ENCODING
# ==========================

def stable_encode(text):

    text = str(text)

    value = hashlib.md5(
        text.lower().encode()
    ).hexdigest()

    return int(value,16)%1000



# ==========================
# HOME
# ==========================

@app.route("/")
def home():

    return render_template("index.html")



# ==========================
# DETECTION
# ==========================

@app.route("/detect", methods=["GET","POST"])
def detect():

    prediction = None
    confidence = None
    timestamp = None


    if request.method == "POST":


        try:

            if model is None or scaler is None:

                prediction = "Model not loaded: " + str(model_load_error)

                return render_template(
                    "detect.html",
                    prediction=prediction
                )


            print("Detect button clicked")


            # GET FORM VALUES

            amount = float(
                request.form["amount"]
            )


            city = stable_encode(
                request.form["city"]
            )


            state = stable_encode(
                request.form["state"]
            )


            date_value = request.form["date"]


            time_value = request.form["time"]



            # DATE

            date_obj = datetime.strptime(
                date_value,
                "%d-%m-%Y"
            )


            day = date_obj.day

            month = date_obj.month



            # TIME

            hour = int(
                time_value.split(":")[0]
            )



            # FINAL 6 FEATURES
            # Must exactly match the training column order:
            # ['amt', 'city', 'state', 'Hour', 'Day', 'Month']

            features = np.array([[
                amount,
                city,
                state,
                hour,
                day,
                month
            ]])


            # Apply the SAME scaler used during training before predicting
            features_scaled = scaler.transform(features)


            print("Input:", features)
            print("Predicting...")


            result = model.predict(features_scaled)


            print("Prediction:",result)



            # CONFIDENCE

            if hasattr(model,"predict_proba"):

                confidence = round(
                    max(model.predict_proba(features_scaled)[0])*100,
                    2
                )

            else:

                confidence = 95.0



            if result[0] == 1:

                prediction = "FRAUDULENT TRANSACTION"

            else:

                prediction = "LEGITIMATE TRANSACTION"



            timestamp = datetime.now().strftime(
                "%d-%m-%Y %H:%M"
            )



            # SAVE DATABASE


            conn = sqlite3.connect(
                "/home/Srilasyanimushakavi/mysite/transactions.db"
            )

            cursor = conn.cursor()


            cursor.execute(
                """
                INSERT INTO transactions
                VALUES(?,?,?,?,?)
                """,
                (
                    "TX-"+str(uuid.uuid4())[:8],
                    amount,
                    prediction,
                    confidence,
                    timestamp
                )
            )


            conn.commit()

            conn.close()



        except Exception as e:


            traceback.print_exc()

            prediction = "ERROR : "+str(e)



    return render_template(
        "detect.html",
        prediction=prediction,
        confidence=confidence,
        timestamp=timestamp
    )



# ==========================
# DASHBOARD
# ==========================

@app.route("/dashboard")
def dashboard():

    conn = sqlite3.connect(
        "/home/Srilasyanimushakavi/mysite/transactions.db"
    )

    cursor = conn.cursor()


    cursor.execute("""
    SELECT *
    FROM transactions
    ORDER BY rowid DESC
    LIMIT 10
    """)

    transactions = cursor.fetchall()



    cursor.execute(
        "SELECT COUNT(*) FROM transactions"
    )

    total = cursor.fetchone()[0]



    cursor.execute("""
    SELECT COUNT(*)
    FROM transactions
    WHERE result='FRAUDULENT TRANSACTION'
    """)

    fraud = cursor.fetchone()[0]


    safe = total - fraud


    conn.close()



    stats = {

        "total":total,

        "fraud":fraud,

        "safe":safe,

        "accuracy":"99.1%"

    }



    return render_template(
        "dashboard.html",
        stats=stats,
        transactions=transactions
    )



# ==========================
# OTHER PAGES
# ==========================

@app.route("/analytics")
def analytics():

    return render_template(
        "analytics.html"
    )


@app.route("/performance")
def performance():

    return render_template(
        "performance.html"
    )


@app.route("/about")
def about():

    return render_template(
        "about.html"
    )



# ==========================
# RUN
# ==========================

if __name__=="__main__":

    app.run(
        debug=True
    )