from flask import Flask, request, jsonify, render_template

app = Flask(__name__)

# In-memory storage
rent_records = []
record_id_counter = 1


@app.route("/")
def index():
    """Serve the UI"""
    return render_template("index.html")


@app.route("/calculate-rent", methods=["POST"])
def calculate_rent():
    data = request.get_json()

    if not data or "base_rent" not in data:
        return jsonify({"error": "base_rent is required"}), 400

    base_rent = float(data.get("base_rent", 0))
    utilities = float(data.get("utilities", 0))
    maintenance = float(data.get("maintenance", 0))
    parking = float(data.get("parking", 0))
    late_fee = float(data.get("late_fee", 0))

    total_rent = base_rent + utilities + maintenance + parking + late_fee

    breakdown = {
        "base_rent": base_rent,
        "utilities": utilities,
        "maintenance": maintenance,
        "parking": parking,
        "late_fee": late_fee,
        "total_rent": total_rent,
    }

    return jsonify(breakdown), 200


@app.route("/split-rent", methods=["POST"])
def split_rent():
    data = request.get_json()

    if not data or "total_rent" not in data or "roommates" not in data:
        return jsonify({"error": "total_rent and roommates are required"}), 400

    total_rent = float(data.get("total_rent"))
    roommates = int(data.get("roommates"))

    if roommates <= 0:
        return jsonify({"error": "roommates must be greater than 0"}), 400

    per_person = total_rent / roommates
    split_details = {f"Person {i+1}": round(per_person, 2) for i in range(roommates)}

    return jsonify({"total_rent": total_rent, "split_details": split_details}), 200


@app.route("/rent-record", methods=["POST"])
def add_rent_record():
    global record_id_counter
    data = request.get_json()

    required_fields = ["tenant_name", "month", "year", "amount_paid"]
    if not all(field in data for field in required_fields):
        return jsonify({"error": f"Required fields missing"}), 400

    record = {
        "id": record_id_counter,
        "tenant_name": data["tenant_name"],
        "month": data["month"],
        "year": int(data["year"]),
        "amount_paid": float(data["amount_paid"]),
        "payment_date": data.get("payment_date", "N/A"),
    }

    rent_records.append(record)
    record_id_counter += 1

    return jsonify({"message": "Record added successfully", "record": record}), 201


@app.route("/rent-records", methods=["GET"])
def get_rent_records():
    return jsonify({"records": rent_records, "total": len(rent_records)}), 200


@app.route("/annual-summary", methods=["POST"])
def annual_summary():
    data = request.get_json()

    if not data or "monthly_rent" not in data:
        return jsonify({"error": "monthly_rent is required"}), 400

    monthly_rent = float(data["monthly_rent"])
    months_paid = int(data.get("months_paid", 12))

    total_annual = monthly_rent * months_paid
    average_monthly = total_annual / 12

    return (
        jsonify(
            {
                "monthly_rent": monthly_rent,
                "months_paid": months_paid,
                "total_annual_rent": round(total_annual, 2),
                "average_monthly": round(average_monthly, 2),
            }
        ),
        200,
    )


if __name__ == "__main__":
    app.run(debug=True, port=5000)
