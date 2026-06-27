import http.server
import json
import os
import shutil
import urllib.parse
from pathlib import Path

BASE = Path('C:/Users/Austi/set4lyfe-mock')
QUEUE_FILE = BASE / 'review-queue.md'
PENDING = BASE / 'pending'
APPROVED = BASE / 'approved'
DENIED = BASE / 'denied'


def parse_queue():
    entries = []
    if not QUEUE_FILE.exists():
        return entries

    content = QUEUE_FILE.read_text()
    lines = content.split('\n')
    current = {}

    for line in lines:
        line = line.strip()
        if line.startswith('## Design ID:'):
            if current.get('id'):
                entries.append(current)
            current = {'id': line.replace('## Design ID:', '').strip()}
        elif line.startswith('- **Type:**'):
            current['type'] = line.replace('- **Type:**', '').strip()
        elif line.startswith('- **File:**'):
            file_path = line.replace('- **File:**', '').strip().strip('`')
            current['file'] = file_path
        elif line.startswith('- **Status:**'):
            status = line.replace('- **Status:**', '').strip()
            current['status'] = 'approved' if 'approved' in status else 'denied' if 'denied' in status else 'pending'

    if current.get('id'):
        entries.append(current)

    for entry in entries:
        if 'file' in entry:
            f = entry['file']
            entry['file'] = f.replace('pending/', '/pending/').replace('approved/', '/approved/').replace('denied/', '/denied/')

    return entries


def save_queue_status(design_id, status):
    if not QUEUE_FILE.exists():
        return False

    content = QUEUE_FILE.read_text()
    lines = content.split('\n')
    new_lines = []
    in_target = False

    for line in lines:
        if f'## Design ID: {design_id}' in line:
            in_target = True
            new_lines.append(line)
        elif in_target and line.strip().startswith('- **Status:**'):
            if status == 'approved':
                new_lines.append('- **Status:** approved')
            elif status == 'denied':
                new_lines.append('- **Status:** denied')
            else:
                new_lines.append('- **Status:** pending')
            in_target = False
        else:
            new_lines.append(line)

    QUEUE_FILE.write_text('\n'.join(new_lines))
    return True


def move_design(design_id, dest_folder):
    for folder in [PENDING, APPROVED, DENIED]:
        if folder.exists():
            for f in folder.glob(f'*{design_id}*'):
                if f.is_file():
                    dest = dest_folder / f.name
                    shutil.move(str(f), str(dest))
                    return str(dest)
    return None


class ReviewHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)

        if parsed.path == '/queue.json':
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(parse_queue()).encode())
            return

        # Serve review page and static files from BASE
        rel = parsed.path.lstrip('/')
        file_path = BASE / rel
        if file_path.exists() and file_path.is_file():
            mime = {
                '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg',
                '.gif': 'image/gif', '.webp': 'image/webp', '.svg': 'image/svg+xml',
                '.html': 'text/html', '.css': 'text/css', '.js': 'application/javascript',
            }
            ext = file_path.suffix.lower()
            self.send_response(200)
            self.send_header('Content-Type', mime.get(ext, 'application/octet-stream'))
            self.end_headers()
            with open(file_path, 'rb') as f:
                self.wfile.write(f.read())
            return

        self.send_error(404)

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == '/decide':
            length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(length).decode('utf-8')
            params = urllib.parse.parse_qs(body)

            design_id = params.get('id', [''])[0]
            status = params.get('status', [''])[0]

            if not design_id:
                self.send_json({'ok': False, 'error': 'Missing ID'})
                return

            save_queue_status(design_id, status)
            dest = APPROVED if status == 'approved' else DENIED
            move_design(design_id, dest)

            self.send_json({'ok': True})
        else:
            self.send_error(404)

    def send_json(self, data):
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())

    def log_message(self, format, *args):
        pass


if __name__ == '__main__':
    os.chdir(str(BASE))
    server = http.server.HTTPServer(('127.0.0.1', 8899), ReviewHandler)
    print(f'Review server at http://127.0.0.1:8899')
    server.serve_forever()
