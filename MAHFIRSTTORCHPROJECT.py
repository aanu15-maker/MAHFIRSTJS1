import json
import os
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import torch
import torch.nn as nn
import torch.optim as optim


ROOT = Path(__file__).resolve().parent
HOST = "127.0.0.1"
PORT = int(os.environ.get("PORT", "0"))
MAX_TEXT_LENGTH = 500

training_phrases = [
    ("I love this so much", 1),
    ("This is awesome and amazing", 1),
    ("Great job fantastic work", 1),
    ("Super happy and excited", 1),
    ("Best day ever wonderful", 1),
    ("I love the Uniball Air Micro pen so much", 1),
    ("I love this movie", 1),
    ("I love lego", 1),
    ("I hate this terrible thing", 0),
    ("Awful bad and horrible", 0),
    ("Worst experience very sad", 0),
    ("Angry upset and disappointed", 0),
    ("Poor quality totally broken", 0),
]


def text_to_tensor(text):
    vector = torch.zeros(26)
    for char in text.lower():
        if "a" <= char <= "z":
            vector[ord(char) - ord("a")] += 1.0
    if vector.sum() > 0:
        vector = vector / vector.sum()
    return vector


class SentimentNet(nn.Module):
    def __init__(self):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(26, 32),
            nn.ReLU(),
            nn.Linear(32, 16),
            nn.ReLU(),
            nn.Linear(16, 2),
        )

    def forward(self, inputs):
        return self.net(inputs)


def train_model():
    torch.manual_seed(7)
    inputs = torch.stack([text_to_tensor(text) for text, _ in training_phrases])
    labels = torch.tensor([label for _, label in training_phrases], dtype=torch.long)
    model = SentimentNet()
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=0.01)

    model.train()
    for _ in range(300):
        outputs = model(inputs)
        loss = criterion(outputs, labels)
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()

    model.eval()
    return model


model = train_model()


class AppHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def send_json(self, status_code, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/api/status":
            self.send_json(200, {"status": "ready", "model": "PyTorch sentiment model"})
            return
        super().do_GET()

    def do_POST(self):
        if self.path != "/api/analyze":
            self.send_json(404, {"error": "Endpoint not found."})
            return

        try:
            content_length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            self.send_json(400, {"error": "Invalid request length."})
            return
        if content_length <= 0 or content_length > 8192:
            self.send_json(413, {"error": "Request must contain up to 500 characters of text."})
            return

        try:
            request_data = json.loads(self.rfile.read(content_length).decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            self.send_json(400, {"error": "Request body must be valid JSON."})
            return

        text = request_data.get("text") if isinstance(request_data, dict) else None
        if not isinstance(text, str) or not text.strip():
            self.send_json(400, {"error": "Enter a phrase to analyze."})
            return
        if len(text) > MAX_TEXT_LENGTH:
            self.send_json(400, {"error": "Text must be 500 characters or fewer."})
            return

        input_tensor = text_to_tensor(text)
        if input_tensor.sum().item() == 0:
            self.send_json(400, {"error": "Please include at least one English letter."})
            return

        with torch.no_grad():
            probabilities = torch.softmax(model(input_tensor.unsqueeze(0)), dim=1)[0]
            prediction = int(torch.argmax(probabilities).item())
            confidence = float(probabilities[prediction].item() * 100)

        self.send_json(
            200,
            {
                "sentiment": "Positive" if prediction == 1 else "Negative",
                "confidence": confidence,
            },
        )


def main():
    server = ThreadingHTTPServer((HOST, PORT), AppHandler)
    actual_port = server.server_address[1]
    print(f"PyTorch Sentiment Lab is running at http://{HOST}:{actual_port}", flush=True)
    print("Press Ctrl+C to stop the server.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping PyTorch Sentiment Lab.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
