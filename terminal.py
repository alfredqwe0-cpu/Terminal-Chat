from flask import Flask, render_template_string, request, jsonify
from datetime import datetime
import platform
import threading
import webview
from werkzeug.serving import make_server

app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<title>PyTerminal</title>

<style>
* {
    box-sizing: border-box;
}

body {
    margin: 0;
    background: #080b10;
    font-family: monospace;
    color: #00ff88;
    height: 100vh;
    display: flex;
    align-items: center;
    justify-content: center;
}

.terminal {
    width: 90%;
    max-width: 1000px;
    height: 80vh;
    background: #0d1117;
    border: 1px solid #252b35;
    border-radius: 12px;
    overflow: hidden;
    box-shadow: 0 0 40px #00ff8815;
}

.top {
    height: 45px;
    background: #191f29;
    display: flex;
    align-items: center;
    padding: 0 15px;
    gap: 8px;
}

.dot {
    width: 12px;
    height: 12px;
    border-radius: 50%;
}

.red { background: #ff5f57; }
.yellow { background: #febc2e; }
.green { background: #28c840; }

.title {
    color: #aaa;
    margin-left: auto;
    margin-right: auto;
    font-size: 13px;
}

.screen {
    padding: 20px;
    height: calc(100% - 45px);
    overflow-y: auto;
    font-size: 14px;
    line-height: 1.7;
}

.output {
    white-space: pre-wrap;
    color: #b5c5d5;
}

.input-line {
    display: flex;
    gap: 10px;
}

.prompt {
    color: #00ff88;
    white-space: nowrap;
}

input {
    background: transparent;
    border: none;
    outline: none;
    color: #fff;
    font-family: monospace;
    font-size: 14px;
    width: 100%;
}

.welcome {
    color: #00ff88;
    margin-bottom: 20px;
}
</style>
</head>

<body>
<div class="terminal">
    <div class="top">
        <div class="dot red"></div>
        <div class="dot yellow"></div>
        <div class="dot green"></div>
        <div class="title">PyTerminal — Python Shell</div>
    </div>

    <div class="screen" id="screen">
        <div class="welcome">
            PYTERMINAL v1.0<br>
            Welcome to your desktop terminal.<br>
            Type 'help' to see commands.
        </div>

        <div id="history"></div>

        <div class="input-line">
            <span class="prompt">admin@macOS:~$</span>
            <input id="command" autofocus autocomplete="off">
        </div>
    </div>
</div>

<script>
const input = document.getElementById("command");
const history = document.getElementById("history");
const screen = document.getElementById("screen");

let commands = [];
let index = 0;

input.addEventListener("keydown", async function(e) {

    if (e.key === "ArrowUp") {
        e.preventDefault();

        if (index > 0) {
            index--;
            input.value = commands[index];
        }
        return;
    }

    if (e.key === "ArrowDown") {
        e.preventDefault();

        if (index < commands.length - 1) {
            index++;
            input.value = commands[index];
        } else {
            index = commands.length;
            input.value = "";
        }
        return;
    }

    if (e.key === "Enter") {
        const cmd = input.value.trim();

        if (!cmd) return;

        commands.push(cmd);
        index = commands.length;

        const line = document.createElement("div");
        const prompt = document.createElement("span");
        prompt.className = "prompt";
        prompt.textContent = "admin@macOS:~$ ";

        line.appendChild(prompt);
        line.appendChild(document.createTextNode(cmd));
        history.appendChild(line);

        input.value = "";

        try {
            const response = await fetch("/command", {
                method: "POST",
                headers: {"Content-Type": "application/json"},
                body: JSON.stringify({command: cmd})
            });

            const data = await response.json();

            if (data.clear) {
                history.innerHTML = "";
            } else {
                const output = document.createElement("div");
                output.className = "output";
                output.textContent = data.output;
                history.appendChild(output);
            }
        } catch (error) {
            const output = document.createElement("div");
            output.className = "output";
            output.textContent = "Connection error.";
            history.appendChild(output);
        }

        screen.scrollTop = screen.scrollHeight;
    }
});

document.addEventListener("click", () => input.focus());
</script>
</body>
</html>
"""


@app.route("/")
def home():
    return render_template_string(HTML)


@app.route("/command", methods=["POST"])
def command():
    cmd = request.json.get("command", "").strip()

    if not cmd:
        return jsonify({"output": ""})

    commands = [part.strip() for part in cmd.split("&") if part.strip()]

    results = []

    for current_cmd in commands:
        parts = current_cmd.split()
        action = parts[0].lower() if parts else ""

        if action == "help":
            output = """
AVAILABLE COMMANDS

help       Show commands
clear      Clear terminal
date       Show date
time       Show time
system     System information
hello      Hello message
whoami     Current user
version    Terminal version
echo       Print text
pwd        Current directory
ls         List virtual files
"""

        elif action == "clear":
            return jsonify({"clear": True})

        elif action == "date":
            output = datetime.now().strftime("%d/%m/%Y")

        elif action == "time":
            output = datetime.now().strftime("%H:%M:%S")

        elif action == "system":
            output = (
                f"System: {platform.system()}\n"
                f"Version: {platform.version()}\n"
                f"Architecture: {platform.machine()}"
            )

        elif action == "hello":
            output = "Hello! PyTerminal is working!"

        elif action == "whoami":
            output = "admin"

        elif action == "version":
            output = "PyTerminal v1.0"

        elif action == "echo":
            output = current_cmd[5:].strip()

        elif action == "pwd":
            output = "/home/admin"

        elif action == "ls":
            output = "Desktop  Documents  Downloads  Projects"

        else:
            output = f"Command not found: {action}\nType 'help' for help."

        results.append(f"$ {current_cmd}\n{output}")

    return jsonify({"output": "\n\n".join(results)})
    cmd = request.json.get("command", "").strip()
    parts = cmd.split()
    action = parts[0].lower() if parts else ""

    if action == "help":
        output = """
AVAILABLE COMMANDS

help       Show commands
clear      Clear terminal
date       Show date
time       Show time
system     System information
hello      Hello message
whoami     Current user
version    Terminal version
echo       Print text
pwd        Current directory
ls         List virtual files
"""

    elif action == "clear":
        return jsonify({"clear": True})

    elif action == "date":
        output = datetime.now().strftime("%d/%m/%Y")

    elif action == "time":
        output = datetime.now().strftime("%H:%M:%S")

    elif action == "system":
        output = (
            f"System: {platform.system()}\n"
            f"Version: {platform.version()}\n"
            f"Architecture: {platform.machine()}"
        )

    elif action == "hello":
        output = "Hello! PyTerminal is working!"

    elif action == "whoami":
        output = "admin"

    elif action == "version":
        output = "PyTerminal v1.0"

    elif action == "echo":
        output = cmd[5:].strip()

    elif action == "pwd":
        output = "/home/admin"

    elif action == "ls":
        output = "Desktop  Documents  Downloads  Projects"

    else:
        output = f"Command not found: {action}\nType 'help' for help."

    return jsonify({"output": output})


if __name__ == "__main__":

    server = make_server("127.0.0.1", 0, app)
    port = server.server_port

    server_thread = threading.Thread(
        target=server.serve_forever,
        daemon=True
    )
    server_thread.start()

    try:
        webview.create_window(
            "PyTerminal",
            f"http://127.0.0.1:{port}",
            width=1000,
            height=700,
            min_size=(600, 400),
            background_color="#080b10"
        )

        webview.start()

    finally:
        server.shutdown()