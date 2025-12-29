# 🤖 Chatbot Project (Python + LLM)

A Python-based chatbot powered by a Large Language Model (LLM). This project demonstrates how to build, run, and extend an intelligent conversational assistant using modern NLP techniques.

---

## ✨ Features

* Conversational chatbot using an LLM
* Modular Python codebase
* Easy configuration and extension
* Supports prompt customization
* Ready for local development or API-based deployment

---

## 🧠 How It Works

1. User input is captured from the CLI, UI, or API.
2. The input is formatted into a prompt.
3. The prompt is sent to an LLM (e.g., OpenAI, local model, or other provider).
4. The model generates a response.
5. The response is returned to the user.

---

## 🏗️ Project Structure

```text
├── core
│   ├── ai.py                 # core & structure of ai
│   ├── prompt.py             # reed prompts
│   └── tools
│       ├── html_to_data.py   # convert html to json
│       └── vector_db.py      # creat db file & search in db
├── data
│   ├── data.json
│   ├── dhaunion.html
│   └── dnaunion_db
│       └── chroma.sqlite3    # database file
├── prompts
│   ├── safety.txt
│   └── system.txt
├── .env                      # api key and ai model
├── main.py
├── README.md
└── requirements.txt
```

---

## 🚀 Getting Started

### 1️⃣ Clone the Repository

```bash
git clone https://github.com/your-username/your-chatbot-repo.git
cd your-chatbot-repo
```

### 2️⃣ Create a Virtual Environment (Recommended)

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3️⃣ Install Dependencies

1. python modules :
    ```bash
    pip install -r requirements.txt
    ```

2.  install ollama and its requirements:
    * windows: https://ollama.com/download/OllamaSetup.exe
    * mac: https://ollama.com/download/Ollama.dmg
    * linux : curl -fsSL https://ollama.com/install.sh | sh

    in powershell:
    ```bash
    olamma pull qwen2.5:7b
    ```
    ```bash
    olamma pull bge-m3
    ```

### 4️⃣ Set Environment Variables

Create a `.env` file based on `.env.example`:

```env
LLM_API_KEY=your_api_key_here
MODEL_NAME=your_model_name
```

---

## ▶️ Running the Chatbot

```bash
python main.py
```

You can then start chatting with the bot in the terminal (or via your chosen interface).

---

## 🔧 Configuration

Common configuration options:

* **Model name** – Choose which LLM to use
* **Temperature** – Control response creativity
* **Max tokens** – Limit response length
* **System prompt** – Define chatbot behavior

These can be configured in:

* Environment variables
* A config file
* Directly in code

---

## 🧪 Example Usage

```text
User: اطلاعات آقاای موسی تمیزی رو بده
Bot: شماره داخلی:....
```

---

## 🛠️ Technologies Used

* Python 3.9+
* Large Language Model (LLM)
* dotenv (environment management)
* Requests / SDK (depending on LLM provider)

---

## 📌 Roadmap

* [ ] Add conversation memory
* [ ] Add web or GUI interface
* [ ] Support multiple LLM providers
* [ ] Logging and analytics
* [ ] Unit tests

---

## 📄 License

This project is licensed under the MIT License.

---
