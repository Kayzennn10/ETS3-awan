import os
from flask import Flask, render_template, request

app = Flask(__name__)

# ──────────────────────────────────────────────
# ConfigMap-ready: semua ambang batas dari ENV
# ──────────────────────────────────────────────

# BMI thresholds
BMI_UNDERWEIGHT  = float(os.environ.get("BMI_UNDERWEIGHT",  "18.5"))
BMI_NORMAL_MAX   = float(os.environ.get("BMI_NORMAL_MAX",   "24.9"))
BMI_OVERWEIGHT   = float(os.environ.get("BMI_OVERWEIGHT",   "29.9"))

# Blood pressure thresholds (systolic / diastolic)
BP_NORMAL_SYS    = int(os.environ.get("BP_NORMAL_SYS",    "120"))
BP_NORMAL_DIA    = int(os.environ.get("BP_NORMAL_DIA",     "80"))
BP_ELEVATED_SYS  = int(os.environ.get("BP_ELEVATED_SYS",  "129"))
BP_HIGH1_SYS     = int(os.environ.get("BP_HIGH1_SYS",     "139"))
BP_HIGH1_DIA     = int(os.environ.get("BP_HIGH1_DIA",      "89"))
BP_HIGH2_SYS     = int(os.environ.get("BP_HIGH2_SYS",     "180"))
BP_HIGH2_DIA     = int(os.environ.get("BP_HIGH2_DIA",     "120"))

APP_TITLE        = os.environ.get("APP_TITLE", "HealthCheck SDG 3")
APP_VERSION      = os.environ.get("APP_VERSION", "1.0.0")


def classify_bmi(bmi: float) -> dict:
    if bmi < BMI_UNDERWEIGHT:
        return {"label": "Berat Badan Kurang", "level": "warning",
                "advice": "Tingkatkan asupan kalori bergizi. Konsultasikan ke dokter atau ahli gizi."}
    elif bmi <= BMI_NORMAL_MAX:
        return {"label": "Normal / Ideal", "level": "success",
                "advice": "Pertahankan pola makan seimbang dan aktivitas fisik rutin."}
    elif bmi <= BMI_OVERWEIGHT:
        return {"label": "Kelebihan Berat Badan", "level": "warning",
                "advice": "Kurangi asupan kalori berlebih dan tingkatkan aktivitas fisik."}
    else:
        return {"label": "Obesitas", "level": "danger",
                "advice": "Segera konsultasikan ke dokter. Risiko penyakit kardiovaskular & diabetes meningkat."}


def classify_bp(sys: int, dia: int) -> dict:
    if sys < BP_NORMAL_SYS and dia < BP_NORMAL_DIA:
        return {"label": "Normal", "level": "success",
                "advice": "Tekanan darah Anda ideal. Pertahankan gaya hidup sehat."}
    elif sys <= BP_ELEVATED_SYS and dia < BP_NORMAL_DIA:
        return {"label": "Meningkat (Elevated)", "level": "warning",
                "advice": "Kurangi asupan garam & kafein. Rutin berolahraga minimal 30 menit/hari."}
    elif sys <= BP_HIGH1_SYS or dia <= BP_HIGH1_DIA:
        return {"label": "Hipertensi Tahap 1", "level": "warning",
                "advice": "Ubah gaya hidup segera. Pertimbangkan konsultasi medis untuk pemantauan rutin."}
    elif sys <= BP_HIGH2_SYS or dia <= BP_HIGH2_DIA:
        return {"label": "Hipertensi Tahap 2", "level": "danger",
                "advice": "Diperlukan penanganan medis. Segera hubungi dokter Anda."}
    else:
        return {"label": "Krisis Hipertensi", "level": "critical",
                "advice": "DARURAT MEDIS. Hubungi layanan gawat darurat segera (119)."}


@app.route("/", methods=["GET"])
def index():
    config = {
        "bmi_underweight": BMI_UNDERWEIGHT,
        "bmi_normal_max":  BMI_NORMAL_MAX,
        "bmi_overweight":  BMI_OVERWEIGHT,
        "bp_normal_sys":   BP_NORMAL_SYS,
        "bp_normal_dia":   BP_NORMAL_DIA,
        "app_title":       APP_TITLE,
        "app_version":     APP_VERSION,
    }
    return render_template("index.html", config=config)


@app.route("/check-bmi", methods=["POST"])
def check_bmi():
    try:
        weight = float(request.form["weight"])
        height = float(request.form["height"]) / 100  # cm → m
        if weight <= 0 or height <= 0:
            raise ValueError
        bmi    = round(weight / (height ** 2), 1)
        result = classify_bmi(bmi)
        result["bmi"] = bmi
    except (ValueError, KeyError):
        result = {"error": "Input tidak valid. Pastikan berat dan tinggi badan diisi dengan benar."}

    # FIX: Memasukkan semua config agar Jinja2 tidak kebingungan
    config = {
        "bmi_underweight": BMI_UNDERWEIGHT,
        "bmi_normal_max":  BMI_NORMAL_MAX,
        "bmi_overweight":  BMI_OVERWEIGHT,
        "bp_normal_sys":   BP_NORMAL_SYS,
        "bp_normal_dia":   BP_NORMAL_DIA,
        "app_title":       APP_TITLE,
        "app_version":     APP_VERSION,
    }
    return render_template("index.html", bmi_result=result, active_tab="bmi", config=config)


@app.route("/check-bp", methods=["POST"])
def check_bp():
    try:
        sys_val = int(request.form["systolic"])
        dia_val = int(request.form["diastolic"])
        if sys_val <= 0 or dia_val <= 0:
            raise ValueError
        result = classify_bp(sys_val, dia_val)
        result["systolic"]  = sys_val
        result["diastolic"] = dia_val
    except (ValueError, KeyError):
        result = {"error": "Input tidak valid. Pastikan nilai sistolik dan diastolik diisi dengan benar."}

    # FIX: Memasukkan semua config agar Jinja2 tidak kebingungan
    config = {
        "bmi_underweight": BMI_UNDERWEIGHT,
        "bmi_normal_max":  BMI_NORMAL_MAX,
        "bmi_overweight":  BMI_OVERWEIGHT,
        "bp_normal_sys":   BP_NORMAL_SYS,
        "bp_normal_dia":   BP_NORMAL_DIA,
        "app_title":       APP_TITLE,
        "app_version":     APP_VERSION,
    }
    return render_template("index.html", bp_result=result, active_tab="bp", config=config)


@app.route("/healthz")
def health():
    return {"status": "ok", "version": APP_VERSION}, 200


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    app.run(host="0.0.0.0", port=port, debug=debug)