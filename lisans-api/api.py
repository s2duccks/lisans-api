from flask import Flask, request, jsonify
import sqlite3

app = Flask(__name__)

DB = "keys.db"

# ... senin mevcut kodunun tamamı ...