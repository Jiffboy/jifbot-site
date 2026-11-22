from flask import Blueprint, request
import sqlite3
import os
import json

cheesechase_endpoint = Blueprint('cheesechase_endpoint', __name__)


@cheesechase_endpoint.route('/api/cheese/submitscore', methods=['POST'])
def submitscore():
    data = request.get_json()
    user_key = data["user_key"]
    version = data["version"]
    scores = data["scores"]

    connection = sqlite3.connect(os.getenv('JIFBOT_DB'))
    cursor = connection.cursor()

    target = cursor.execute(f"SELECT UserId FROM User WHERE CheeseChaseKey = ?", (user_key,))
    id = target.fetchone()
    user_id = id[0]

    for score in scores:
        map = score["map"]
        character = score["character"]
        mode = score["mode"]
        time = score["time"]
        seed = score["seed"]

        target = cursor.execute("""SELECT Time FROM CheeseChaseTime
            WHERE UserId = ? AND Map = ? AND Character = ? AND Mode = ? AND Version = ?
        """, (user_id, map, character, mode, version))
        curr_time = target.fetchone()

        if curr_time is None:
            cursor.execute("""
                INSERT INTO CheeseChaseTime (Version, UserId, Map, Character, Mode, Time, Seed)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (version, user_id, map, character, mode, time, seed))

        elif time < curr_time[0]:
            cursor.execute("""UPDATE CheeseChaseTime SET Time = ?, Seed = ?
                WHERE UserId = ? AND Map = ? AND Character = ? AND Mode = ? AND Version = ?
            """, (time, seed, user_id, map, character, mode, version))

    connection.commit()
    connection.close()
    return json.dumps({"message": "Submitted successfully"})


@cheesechase_endpoint.route('/api/cheese/validatekey', methods=['POST'])
def validatekey():
    data = request.get_json()
    key = data["key"]

    connection = sqlite3.connect(os.getenv('JIFBOT_DB'))
    cursor = connection.cursor()

    target = cursor.execute(f"SELECT Name FROM User WHERE CheeseChaseKey = ?", (key,))
    name = target.fetchone()

    if name is None:
        return json.dumps({"valid": False, "username": ""})
    return json.dumps({"valid": True, "username": name[0]})
