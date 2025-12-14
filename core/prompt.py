import os

def load_prompt(path):
    text = ""

    for name in os.listdir(path):
        if name.endswith(".txt"):
            file_path = os.path.join(path, name)
            with open(file_path, "r", encoding="utf-8") as f:
                text += f.read() + "\n\n"

    return text

# print(load_prompt("E:/dnaunion/prompts"))