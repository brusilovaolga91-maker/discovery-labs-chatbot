from flask import Flask, render_template, request, jsonify

from bot import ChatBot

app = Flask(__name__)
bot = ChatBot(mode="tfidf")


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    message = request.json.get("message", "")
    return jsonify({"reply": bot.reply(message)})


if __name__ == "__main__":
    app.run(debug=True)
