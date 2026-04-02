import csv
import os
import re
from datetime import datetime

from flask import Flask, render_template, request

app = Flask(__name__)
CSV_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "submissions.csv")

# Validation function
def validate(form):
    errors = {}
    fields = {}
    for key in ("first_name", "last_name", "email", "phone"):
        fields[key] = form.get(key, "").strip()

    if not fields["first_name"]:
        errors["first_name"] = "First name is required."
    elif len(fields["first_name"]) > 100:
        errors["first_name"] = "First name must be 100 characters or fewer."

    if not fields["last_name"]:
        errors["last_name"] = "Last name is required."
    elif len(fields["last_name"]) > 100:
        errors["last_name"] = "Last name must be 100 characters or fewer."

    if not fields["email"]:
        errors["email"] = "Email is required."
    elif not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", fields["email"]):
        errors["email"] = "Please enter a valid email address."

    if not fields["phone"]:
        errors["phone"] = "Phone number is required."
    else:
        digits = re.sub(r"\D", "", fields["phone"])
        if not (10 <= len(digits) <= 15):
            errors["phone"] = "Please enter a valid phone number (10–15 digits)."

    return fields, errors


def save(fields):
    write_header = not os.path.exists(CSV_FILE)
    with open(CSV_FILE, "a", newline="") as f:
        writer = csv.writer(f)
        if write_header:
            writer.writerow(["timestamp", "first_name", "last_name", "email", "phone"])
        writer.writerow([
            datetime.now().isoformat(),
            fields["first_name"],
            fields["last_name"],
            fields["email"],
            fields["phone"],
        ])


@app.route("/", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        fields, errors = validate(request.form)
        if errors:
            return render_template("form.html", errors=errors, fields=fields, success=False)
        save(fields)
        return render_template("form.html", success=True, fields={}, errors={})
    return render_template("form.html", errors={}, fields={}, success=False)


if __name__ == "__main__":
    app.run(debug=True)
