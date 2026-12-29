import tkinter as tk
from tkinter import scrolledtext
import torch
import torch.nn as nn
import torch.optim as optim

# 1. Pure-PyTorch Text Encoder
def text_to_tensor(text):
    vec = torch.zeros(26)
    for char in text.lower():
        if 'a' <= char <= 'z':
            vec[ord(char) - ord('a')] += 1.0
    if vec.sum() > 0:
        vec = vec / vec.sum()
    return vec

# 2. Training Data (0 = Negative, 1 = Positive)
training_phrases = [
    ("I love this so much", 1),
    ("This is awesome and amazing", 1),
    ("Great job fantastic work", 1),
    ("Super happy and excited", 1),
    ("Best day ever wonderful", 1),
    ("I love the Uniball Air Micro pen so much", 1),
    ("I love this movie", 1),
    ("I hate this terrible thing", 0),
    ("Awful bad and horrible", 0),
    ("Worst experience very sad", 0),
    ("Angry upset and disappointed", 0),
    ("Poor quality totally broken", 0),
]

X_train = torch.stack([text_to_tensor(text) for text, _ in training_phrases])
y_train = torch.tensor([label for _, label in training_phrases], dtype=torch.long)

# 3. Build the Neural Network
class SentimentNet(nn.Module):
    def __init__(self):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(26, 32),
            nn.ReLU(),
            nn.Linear(32, 16),
            nn.ReLU(),
            nn.Linear(16, 2)
        )

    def forward(self, x):
        return self.net(x)

model = SentimentNet()
criterion = nn.CrossEntropyLoss()
optimizer = optim.Adam(model.parameters(), lr=0.01)

# 4. Train the Model
for epoch in range(300):
    outputs = model(X_train)
    loss = criterion(outputs, y_train)
    optimizer.zero_grad()
    loss.backward()
    optimizer.step()

# 5. Set up the GUI Window & Widgets FIRST
root = tk.Tk()
root.title("PyTorch Sentiment Analyzer")
root.geometry("450x350")

output_area = scrolledtext.ScrolledText(root, wrap=tk.WORD, height=14, state=tk.DISABLED)
output_area.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)

output_area.config(state=tk.NORMAL)
output_area.insert(tk.END, "Model trained! Enter a phrase below.\n" + "-"*40 + "\n")
output_area.config(state=tk.DISABLED)

input_frame = tk.Frame(root)
input_frame.pack(padx=10, pady=(0, 10), fill=tk.X)

entry_box = tk.Entry(input_frame)
entry_box.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
entry_box.focus()

# 6. Define the Function AFTER the widgets exist
def analyze_text(event=None):
    user_text = entry_box.get().strip()
    if not user_text:
        return
    
    if user_text.lower() == 'quit':
        entry_box.config(state=tk.DISABLED)
        submit_btn.config(state=tk.DISABLED)
        
        output_area.config(state=tk.NORMAL)
        output_area.insert(tk.END, "Quitting program...\n")
        output_area.see(tk.END)
        output_area.config(state=tk.DISABLED)
        
        root.after(1500, root.quit)
        return

    with torch.no_grad():
        input_tensor = text_to_tensor(user_text).unsqueeze(0)
        raw_scores = model(input_tensor)
        probabilities = torch.softmax(raw_scores, dim=1)[0]
        
        pred_class = torch.argmax(probabilities).item()
        confidence = probabilities[pred_class].item() * 100
        label = "POSITIVE" if pred_class == 1 else "NEGATIVE"

    output_area.config(state=tk.NORMAL)
    output_area.insert(tk.END, f"You: {user_text}\n")
    output_area.insert(tk.END, f"Prediction: {label} ({confidence:.1f}% confidence)\n" + "-"*40 + "\n")
    output_area.see(tk.END)
    output_area.config(state=tk.DISABLED)
    
    entry_box.delete(0, tk.END)

# 7. Connect the Button & Enter Key to the Function
entry_box.bind("<Return>", analyze_text)

submit_btn = tk.Button(input_frame, text="Analyze", command=analyze_text)
submit_btn.pack(side=tk.RIGHT)

# 8. Start the Window Loop & Clean Up on Exit
root.mainloop()
try:
    root.destroy()
except tk.TclError:
    pass
