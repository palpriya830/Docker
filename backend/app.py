from flask import Flask, request,jsonify
import json
from dotenv import load_dotenv,find_dotenv
import pymongo
import os

app = Flask(__name__)

env_path = find_dotenv()
print("Environment file found:", bool(env_path))
load_dotenv(env_path)

MONGO_URL = os.getenv("MONGO_URL")
print("MongoDB URL loaded:", bool(MONGO_URL))
# print("MongoDB connection type:",
#       "Atlas" if MONGO_URL and MONGO_URL.startswith("mongodb+srv://")
#       else "Local or other")

client = pymongo.MongoClient(
    MONGO_URL,
    serverSelectionTimeoutMS=5000
)

db = client.test
collection = db['signup_users']       # collection stores signup information.
todo_collection = db['todo_items']    # todo_collection stores To-Do information.

# 1 .Create a Flask application with an /api route. When this route is accessed, it should return a JSON list. The data should be stored in a backend file, read from it, and sent as a response. 
@app.route('/api', methods=['GET'])
def get_data():
    try:
        with open("data.json", "r") as file:
            data = json.load(file)

        print(type(data))
        return jsonify(data)   # Converts Python data into a JSON HTTP response
    # return data
    except FileNotFoundError:
        return jsonify({"error": "Data file not found"}), 404
    except json.JSONDecodeError:
        return jsonify({"error": "Invalid JSON format"}), 500


@app.route('/submit', methods=['POST'])
def submit():
    try:
        form_data = request.get_json()

        # print(form_data)
        if not form_data:
            return jsonify({"error": "No data received"}), 400

        result = collection.insert_one(form_data)

        if not isinstance(form_data, dict) or not form_data:
            return jsonify({"error": "Invalid or empty JSON data"}), 400

        return jsonify({
            "message": "Data inserted successfully",
            "inserted_id": str(result.inserted_id)
        }), 201
    
    except pymongo.errors.PyMongoError:
        app.logger.exception("MongoDB operation failed")
        return jsonify({"error": "Database operation failed"}), 500


@app.route('/submittodoitem', methods=['POST'])
def submit_todo_item():
    try:
        # Step 1: Receive JSON data
        todo_data = request.get_json()

        # Step 2: Validate received data
        if not isinstance(todo_data, dict):
            return jsonify({"error": "Invalid JSON data"}), 400

        item_name = todo_data.get("itemName")
        item_id = todo_data.get("itemId")
        item_uuid = todo_data.get("itemUuid")
        item_hash = todo_data.get("itemHash")
        item_description = todo_data.get("itemDescription")

        # Step 3: Check required fields
        if not all([item_name, item_id, item_uuid, item_hash, item_description]):
            return jsonify({
                "error": "All five fields are required"
            }), 400

        # Step 4: Validate Item ID
        try:
            item_id = int(item_id)
        except (ValueError, TypeError):
            return jsonify({
                "error": "Item ID must be a valid number"
            }), 400

        # Step 5: Prepare MongoDB document
        todo_document = {
            "itemName": item_name,
            "itemId": item_id,
            "itemUuid": item_uuid,
            "itemHash": item_hash,
            "itemDescription": item_description
        }

        # Step 6: Insert into MongoDB
        result = todo_collection.insert_one(todo_document)

        # Step 7: Return response
        return jsonify({
            "message": "To-Do item inserted successfully",
            "inserted_id": str(result.inserted_id)
        }), 201

    except pymongo.errors.PyMongoError:
        app.logger.exception("MongoDB operation failed")
        return jsonify({
            "error": "Database operation failed"
        }), 500

    
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=9000, debug=True)