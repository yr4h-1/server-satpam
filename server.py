from flask import Flask, request, jsonify
from flask_socketio import SocketIO, emit
import json, os, datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = 'satpam_stikes_husada_2026'
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

# File penyimpanan data
DIR = os.path.dirname(os.path.abspath(__file__))
FILE_CHAT   = os.path.join(DIR, 'chat.json')
FILE_AGENDA = os.path.join(DIR, 'agenda.json')

def baca(path):
    if os.path.exists(path):
        with open(path,'r',encoding='utf-8') as f:
            return json.load(f)
    return []

def tulis(path, data):
    with open(path,'w',encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

# ===== REST API =====

@app.route('/')
def index():
    return jsonify({'status': 'Server Satpam STIKES Husada Jombang aktif'})

# --- CHAT ---
@app.route('/chat', methods=['GET'])
def get_chat():
    return jsonify(baca(FILE_CHAT))

@app.route('/chat', methods=['POST'])
def post_chat():
    data = request.get_json()
    if not data or not data.get('pesan'):
        return jsonify({'error': 'pesan kosong'}), 400
    chat = baca(FILE_CHAT)
    item = {
        'id': len(chat) + 1,
        'nama': data.get('nama', 'ANGGOTA'),
        'pesan': data['pesan'],
        'waktu': datetime.datetime.now().strftime('%d/%m %H:%M')
    }
    chat.append(item)
    tulis(FILE_CHAT, chat)
    # broadcast ke semua client SocketIO
    socketio.emit('pesan_baru', item)
    return jsonify({'ok': True, 'item': item})

# --- AGENDA ---
@app.route('/agenda', methods=['GET'])
def get_agenda():
    return jsonify(baca(FILE_AGENDA))

@app.route('/agenda', methods=['POST'])
def post_agenda():
    data = request.get_json()
    if not data or not data.get('judul'):
        return jsonify({'error': 'judul kosong'}), 400
    agenda = baca(FILE_AGENDA)
    item = {
        'id': len(agenda) + 1,
        'judul': data['judul'],
        'tanggal': data.get('tanggal', '-'),
        'waktu': data.get('waktu', '-'),
        'tempat': data.get('tempat', '-'),
        'oleh': data.get('oleh', 'ANGGOTA')
    }
    agenda.append(item)
    tulis(FILE_AGENDA, agenda)
    socketio.emit('agenda_baru', item)
    return jsonify({'ok': True, 'item': item})

@app.route('/agenda/<int:id_item>', methods=['DELETE'])
def hapus_agenda(id_item):
    agenda = baca(FILE_AGENDA)
    agenda = [a for a in agenda if a.get('id') != id_item]
    tulis(FILE_AGENDA, agenda)
    socketio.emit('agenda_hapus', {'id': id_item})
    return jsonify({'ok': True})

# ===== SOCKETIO =====
@socketio.on('connect')
def on_connect():
    print(f'Client terhubung: {request.sid}')

@socketio.on('disconnect')
def on_disconnect():
    print(f'Client terputus: {request.sid}')

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    socketio.run(app, host='0.0.0.0', port=port)
