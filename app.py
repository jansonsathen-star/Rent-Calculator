from flask import Flask, request, jsonify

app = Flask(__name__)

# In-memory storage for rent records
rent_records = []
record_id_counter = 1


@app.route("/calculate-rent", methods=["POST"])
def calculate_rent():
    """
    Calculate monthly rent with all charges
    Expected JSON: {
        "base_rent": float,
        "utilities": float (optional),
        "maintenance": float (optional),
        "parking": float (optional),
        "late_fee": float (optional)
    }
    """
    data = request.get_json()

    if not data or "base_rent" not in data:
        return jsonify({"error": "base_rent is required"}), 400

    base_rent = data.get("base_rent", 0)
    utilities = data.get("utilities", 0)
    maintenance = data.get("maintenance", 0)
    parking = data.get("parking", 0)
    late_fee = data.get("late_fee", 0)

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
    """
    Split rent among roommates
    Expected JSON: {
        "total_rent": float,
        "roommates": int,
        "custom_split": dict (optional) e.g., {"person1": 40, "person2": 60}
    }
    """
    data = request.get_json()

    if not data or "total_rent" not in data or "roommates" not in data:
        return jsonify({"error": "total_rent and roommates are required"}), 400

    total_rent = data.get("total_rent")
    roommates = data.get("roommates")
    custom_split = data.get("custom_split", {})

    if roommates <= 0:
        return jsonify({"error": "roommates must be greater than 0"}), 400

    if custom_split:
        # Custom percentage split
        total_percentage = sum(custom_split.values())
        if total_percentage != 100:
            return jsonify({"error": "custom_split percentages must sum to 100"}), 400

        split_details = {
            person: (percentage / 100) * total_rent
            for person, percentage in custom_split.items()
        }
    else:
        # Equal split
        per_person = total_rent / roommates
        split_details = {f"person_{i+1}": per_person for i in range(roommates)}

    return jsonify({"total_rent": total_rent, "split_details": split_details}), 200


@app.route("/rent-record", methods=["POST"])
def add_rent_record():
    """
    Add a rent payment record
    Expected JSON: {
        "tenant_name": str,
        "month": str,
        "year": int,
        "amount_paid": float,
        "payment_date": str
    }
    """
    global record_id_counter
    data = request.get_json()

    required_fields = ["tenant_name", "month", "year", "amount_paid"]
    if not all(field in data for field in required_fields):
        return jsonify({"error": f"Required fields: {required_fields}"}), 400

    record = {
        "id": record_id_counter,
        "tenant_name": data["tenant_name"],
        "month": data["month"],
        "year": data["year"],
        "amount_paid": data["amount_paid"],
        "payment_date": data.get("payment_date", "N/A"),
    }

    rent_records.append(record)
    record_id_counter += 1

    return jsonify({"message": "Record added successfully", "record": record}), 201


@app.route("/rent-records", methods=["GET"])
def get_rent_records():
    """Get all rent records"""
    return jsonify({"records": rent_records, "total": len(rent_records)}), 200


@app.route("/rent-record/<int:record_id>", methods=["GET"])
def get_rent_record(record_id):
    """Get specific rent record by ID"""
    record = next((r for r in rent_records if r["id"] == record_id), None)

    if not record:
        return jsonify({"error": "Record not found"}), 404

    return jsonify(record), 200


@app.route("/annual-summary", methods=["POST"])
def annual_summary():
    """
    Calculate annual rent summary
    Expected JSON: {
        "monthly_rent": float,
        "months_paid": int (optional, default 12)
    }
    """
    data = request.get_json()

    if not data or "monthly_rent" not in data:
        return jsonify({"error": "monthly_rent is required"}), 400

    monthly_rent = data["monthly_rent"]
    months_paid = data.get("months_paid", 12)

    total_annual = monthly_rent * months_paid
    average_monthly = total_annual / 12

    return (
        jsonify(
            {
                "monthly_rent": monthly_rent,
                "months_paid": months_paid,
                "total_annual_rent": total_annual,
                "average_monthly": average_monthly,
            }
        ),
        200,
    )


@app.route("/health", methods=["GET"])
def health_check():
    """Health check endpoint"""
    return jsonify({"status": "healthy", "service": "Rent Calculator API"}), 200


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
