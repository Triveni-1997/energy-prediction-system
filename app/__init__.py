from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
import joblib
import numpy as np
import os
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from app.models import db, Prediction, User

def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'super-secret-key-change-in-production'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///energy.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    db.init_app(app)
    login_manager = LoginManager()
    login_manager.login_view = 'login'
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    with app.app_context():
        db.create_all()

    model_path = os.path.join(os.getcwd(), 'models_saved', 'energy_model.pkl')
    model = joblib.load(model_path) if os.path.exists(model_path) else None

    # --- AUTHENTICATION ---
    @app.route('/login', methods=['GET', 'POST'])
    def login():
        if current_user.is_authenticated: return redirect(url_for('dashboard'))
        if request.method == 'POST':
            user = User.query.filter_by(username=request.form.get('username')).first()
            if user and user.check_password(request.form.get('password')):
                login_user(user)
                return redirect(url_for('dashboard'))
            flash('Invalid username or password')
        return render_template('login.html')

    @app.route('/register', methods=['GET', 'POST'])
    def register():
        if current_user.is_authenticated: return redirect(url_for('dashboard'))
        if request.method == 'POST':
            if User.query.filter_by(username=request.form.get('username')).first():
                flash('Username already exists')
            else:
                new_user = User(username=request.form.get('username'))
                new_user.set_password(request.form.get('password'))
                db.session.add(new_user)
                db.session.commit()
                return redirect(url_for('login'))
        return render_template('register.html')

    @app.route('/logout')
    @login_required
    def logout():
        logout_user()
        return redirect(url_for('login'))

    # --- PAGES ---
    @app.route("/")
    @app.route("/dashboard")
    @login_required
    def dashboard():
        total_predictions = Prediction.query.count()
        latest_record = Prediction.query.order_by(Prediction.id.desc()).first()
        latest_prediction = f"{latest_record.predicted_value} kW" if latest_record else "No data"
        
        # FETCH REAL ALERTS FOR DASHBOARD
        alerts = Prediction.query.filter(Prediction.predicted_value >= current_user.alert_threshold).order_by(Prediction.id.desc()).limit(3).all()
        
        dummy_weather = {"temp": 26.9, "humidity": 31, "wind_speed": 3.6, "description": "few clouds"}
        
        return render_template(
            "dashboard.html",
            weather=dummy_weather, alerts=alerts, total_predictions=total_predictions,
            active_alerts=len(alerts), latest_prediction=latest_prediction
        )

    @app.route("/predictions")
    @login_required
    def predictions(): return render_template("predictions.html")

    @app.route("/history")
    @login_required
    def history():
        all_predictions = Prediction.query.order_by(Prediction.timestamp.desc()).all()
        return render_template("history.html", predictions=all_predictions)

    @app.route("/alerts")
    @login_required
    def alerts_page(): 
        # FETCH ALL ALERTS
        all_alerts = Prediction.query.filter(Prediction.predicted_value >= current_user.alert_threshold).order_by(Prediction.id.desc()).all()
        return render_template("alerts.html", alerts=all_alerts)

    @app.route("/settings", methods=['GET', 'POST'])
    @login_required
    def settings(): 
        if request.method == 'POST':
            # Update Threshold
            new_threshold = request.form.get('alert_threshold')
            if new_threshold:
                current_user.alert_threshold = float(new_threshold)
            
            # Update Password (if provided)
            new_password = request.form.get('new_password')
            if new_password and len(new_password) > 0:
                current_user.set_password(new_password)
                
            db.session.commit()
            flash('Settings updated successfully!')
            return redirect(url_for('settings'))
            
        return render_template("settings.html")

    # --- APIS ---
    @app.route('/api/weather')
    @login_required
    def api_weather():
        city = request.args.get('city', 'Bengaluru')
        weather_database = {
            "Bengaluru": {"temp": 26.9, "humidity": 31, "wind_speed": 3.6, "description": "few clouds"},
            "Mumbai": {"temp": 32.5, "humidity": 75, "wind_speed": 5.2, "description": "humid and warm"},
            "Delhi": {"temp": 18.0, "humidity": 45, "wind_speed": 2.1, "description": "clear sky"}
        }
        return jsonify(weather_database.get(city, weather_database["Bengaluru"]))

    @app.route('/api/history_chart')
    @login_required
    def history_chart():
        recent = Prediction.query.order_by(Prediction.id.desc()).limit(24).all()
        recent = list(reversed(recent))
        return jsonify({
            "labels": [p.timestamp.strftime('%H:%M') for p in recent],
            "values": [p.predicted_value for p in recent]
        })

    @app.route('/api/predict', methods=['POST'])
    @login_required
    def api_predict():
        if model is None: return jsonify({"error": "Model not loaded."}), 500
        try:
            temp = float(request.form.get('temp'))
            humidity = float(request.form.get('humidity'))
            wind_speed = float(request.form.get('wind_speed'))
            usage_1h = float(request.form.get('usage_1h'))
            usage_24h = float(request.form.get('usage_24h'))
            usage_168h = float(request.form.get('usage_168h'))

            features = np.array([[temp, humidity, wind_speed, usage_1h, usage_24h, usage_168h]])
            prediction = round(float(model.predict(features)[0]), 2)

            new_prediction = Prediction(temp=temp, humidity=humidity, wind_speed=wind_speed, predicted_value=prediction)
            db.session.add(new_prediction)
            db.session.commit()

            return jsonify({"prediction": prediction})
        except Exception as e:
            return jsonify({"error": str(e)}), 400

    return app