from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO, emit
from src.core.assistant import MayAssistant
from src.core.config import Config
import os


config = Config()
app = Flask(__name__, template_folder='templates', static_folder='static')
app.config['SECRET_KEY'] = os.getenv('FLASK_SECRET', 'change-me')
socketio = SocketIO(app, cors_allowed_origins='*')


assistant = MayAssistant(config.gemini_api_key)


@app.route('/')
def index():
return render_template('index.html')


@app.route('/api/chat', methods=['POST'])
def chat_api():
payload = request.json or {}
msg = payload.get('message', '')
context = payload.get('context')
response = assistant.process_query(msg)
return jsonify({'response': response})


# WebSocket handlers for real-time
@socketio.on('connect')
def handle_connect():
emit('system', {'message': 'connected'})


@socketio.on('user_message')
def handle_user_message(data):
msg = data.get('message','')
# Optionally attach conversation context here
response = assistant.process_query(msg)
emit('assistant_message', {'message': response})


if __name__ == '__main__':
socketio.run(app, host='0.0.0.0', port=5000)