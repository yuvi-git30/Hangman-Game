from flask import Flask, render_template, request, session, jsonify
import random
from flask_session import Session

app = Flask(__name__)
app.secret_key = "your_secret_key_here"  # change to a random secret key
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

words = ["sanya", "puchu"]

hangman_stages = [
    """
   -----
   |   |
       |
       |
       |
       |
=========
""",
    """
   -----
   |   |
   O   |
       |
       |
       |
=========
""",
    """
   -----
   |   |
   O   |
   |   |
       |
       |
=========
""",
    """
   -----
   |   |
   O   |
  /|   |
       |
       |
=========
""",
    """
   -----
   |   |
   O   |
  /|\\  |
       |
       |
=========
""",
    """
   -----
   |   |
   O   |
  /|\\  |
  /    |
       |
=========
""",
    """
   -----
   |   |
   O   |
  /|\\  |
  / \\  |
       |
=========
""",
]

MAX_MISTAKES = len(hangman_stages) - 1


def init_game():
    session["word"] = random.choice(words)
    session["guessed"] = []
    session["mistakes"] = 0


@app.route("/")
def index():
    if "word" not in session:
        init_game()
    return render_template("index.html")


@app.route("/guess", methods=["POST"])
def guess():
    data = request.get_json()
    letter = data.get("letter", "").lower()

    if "word" not in session:
        init_game()

    word = session["word"]
    guessed = session["guessed"]
    mistakes = session["mistakes"]

    if letter in guessed or len(letter) != 1 or not letter.isalpha():
        # Invalid guess or repeated, ignore
        pass
    else:
        guessed.append(letter)
        if letter not in word:
            mistakes += 1

    session["guessed"] = guessed
    session["mistakes"] = mistakes

    # Prepare word display
    display_word = " ".join([c if c in guessed else "_" for c in word])
    # Check win/lose
    won = all(c in guessed for c in word)
    lost = mistakes >= MAX_MISTAKES

    response = {
        "display_word": display_word,
        "mistakes": mistakes,
        "hangman_stage": hangman_stages[mistakes],
        "guessed": guessed,
        "won": won,
        "lost": lost,
        "word": word if lost or won else None,
    }

    if won or lost:
        # Reset game for next time
        session.pop("word", None)
        session.pop("guessed", None)
        session.pop("mistakes", None)

    return jsonify(response)


if __name__ == "__main__":
    app.run(debug=True)
