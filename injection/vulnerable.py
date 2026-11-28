@app.route("/internal/support/passengers")
def search_passengers():
    last_name = request.args.get("last_name")
    query = f"SELECT id, email, phone, frequent_flyer_miles FROM passengers " \
            f"WHERE last_name = '{last_name}'"  # <-- ІН'ЄКЦІЯ: дані вклеюються в текст SQL
    rows = db.execute(query)
    return jsonify(rows)
