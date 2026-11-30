from flask import Flask, render_template

def create_app():
    app = Flask(__name__)

    @app.route("/")
    @app.route("/dashboard")
    def dashboard():
        # Dummy data to stop the UndefinedError
        dummy_weather = {
            "temp": 26.9,
            "humidity": 31,
            "wind_speed": 3.6,
            "description": "few clouds"
        }
        
        # Notice that we are passing weather=dummy_weather here
        return render_template(
            "dashboard.html",
            weather=dummy_weather,
            alerts=[],
            total_predictions=0,
            active_alerts=0,
            latest_prediction="No data",
            current_user={"username": "renu"}
        )

    @app.route("/health")
    def health():
        return {"status": "ok"}

    return app