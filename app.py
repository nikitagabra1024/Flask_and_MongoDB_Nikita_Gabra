
from flask import Flask, jsonify, render_template, request, redirect, url_for
from pymongo import MongoClient
from pymongo.errors import PyMongoError
from dotenv import load_dotenv
import json
import os

app = Flask(__name__)

load_dotenv()

mongo_uri = os.getenv("MONGO_URI")

client = None

if mongo_uri:
    client = MongoClient(mongo_uri, serverSelectionTimeoutMS=5000)

if client:
    db = client["flask_db"]
    collection = db["submissions"]


@app.route('/api')
def api():

    with open('data.json', 'r') as file:
        data = json.load(file)

    return jsonify(data)


@app.route('/')
def home():
    return render_template('index.html')


@app.route('/submit', methods=['POST'])
def submit():

    name = request.form.get('name')
    email = request.form.get('email')
    message = request.form.get('message')

    if not name or not email or not message:
        return render_template(
            'index.html',
            error="All fields are required!"
        )

    if not client:
        return render_template(
            'index.html',
            error="MongoDB connection is not configured!"
        )

    try:
        client.admin.command('ping')

        collection.insert_one({
            "name": name,
            "email": email,
            "message": message
        })

        return redirect(url_for('success'))

    except PyMongoError as e:
        return render_template(
            'index.html',
            error=f"Database error: {str(e)}"
        )


@app.route('/success')
def success():
    return render_template('success.html')


if __name__ == '__main__':
    app.run(debug=True)
