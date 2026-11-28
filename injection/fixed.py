@app.route("/internal/support/passengers")
def search_passengers():
    last_name = request.args.get("last_name")
    query = "SELECT id, email, phone, frequent_flyer_miles FROM passengers " \
            "WHERE last_name = ?"
    rows = db.execute(query, (last_name,))
    return jsonify(rows)
