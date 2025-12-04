from flask import Flask, render_template, request, redirect, url_for, session
import random

app = Flask(__name__)
app.secret_key = "change-this-secret-key"  # Үүнийг өөрийнхөөрөө солиорой


# ------ Нүүр хуудас ------
@app.route("/")
def index():
    return render_template("index.html")


# ------ 1. Санасан тоог таах ------
@app.route("/guess-number", methods=["GET", "POST"])
def guess_number():
    # Хэрэв шинэ тоглоом эхэлсэн бол санасанг хадгалах
    if "target_number" not in session:
        session["target_number"] = random.randint(1, 100)
        session["attempts"] = 0

    message = ""
    last_guess = None

    if request.method == "POST":
        if "new_game" in request.form:
            session.pop("target_number", None)
            session.pop("attempts", None)
            return redirect(url_for("guess_number"))

        guess = request.form.get("guess")
        if guess:
            try:
                guess_int = int(guess)
                last_guess = guess_int
                session["attempts"] += 1
                target = session["target_number"]

                if guess_int < target:
                    message = "Илүү том тоо байна! 😊"
                elif guess_int > target:
                    message = "Илүү бага тоо байна! 🤏"
                else:
                    message = f"Баяр хүргэе! {session['attempts']} оролдлогоор оллоо! 🎉"
            except ValueError:
                message = "Зөвхөн тоо оруулна уу!"

    return render_template(
        "guess_number.html",
        message=message,
        attempts=session.get("attempts", 0),
        last_guess=last_guess,
    )


# ------ 2. Хайч, Чулуу, Даавуу ------
CHOICES = ["rock", "paper", "scissors"]

@app.route("/rps", methods=["GET", "POST"])
def rps():
    user_choice = None
    computer_choice = None
    result = None

    if request.method == "POST":
        user_choice = request.form.get("choice")
        computer_choice = random.choice(CHOICES)

        if user_choice == computer_choice:
            result = "Тэнцлээ! 😅"
        elif (
            (user_choice == "rock" and computer_choice == "scissors") or
            (user_choice == "paper" and computer_choice == "rock") or
            (user_choice == "scissors" and computer_choice == "paper")
        ):
            result = "Чи хожлоо! 🏆"
        else:
            result = "Компьютер хожлоо! 💻"

    return render_template(
        "rps.html",
        user_choice=user_choice,
        computer_choice=computer_choice,
        result=result
    )


# ------ 3. Зураг таах ------
IMAGE_POOL = [
    {"file": "cat.jpg", "answer": "муур", "hint": "Гэрийн тэжээвэр амьтан."},
    {"file": "dog.jpg", "answer": "нохой", "hint": "Хүний үнэнч найз."},
    {"file": "mountain.jpg", "answer": "уул", "hint": "Ихэнхдээ цасан оройтой, өндөр."},
]


@app.route("/image-guess", methods=["GET", "POST"])
def image_guess():
    message = ""
    hint = ""
    image_file = ""

    if "image_index" not in session:
        session["image_index"] = random.randint(0, len(IMAGE_POOL) - 1)

    idx = session["image_index"]
    image_item = IMAGE_POOL[idx]
    image_file = image_item["file"]
    hint = image_item["hint"]

    if request.method == "POST":
        if "new_image" in request.form:
            session["image_index"] = random.randint(0, len(IMAGE_POOL) - 1)
            return redirect(url_for("image_guess"))

        guess = request.form.get("guess", "").strip().lower()
        correct = image_item["answer"].lower()

        if guess:
            if guess == correct:
                message = f"Зөв таалаа! Энэ бол {image_item['answer']}! 🎉"
            else:
                message = "Буруу байна, дахин оролдоод үз! 🤔"

    return render_template(
        "image_guess.html",
        image_file=image_file,
        hint=hint,
        message=message,
    )


# ------ 4. Фибоначчигийн таавар ------
def generate_fib_sequence(length):
    seq = [0, 1]
    while len(seq) < length:
        seq.append(seq[-1] + seq[-2])
    return seq


@app.route("/fibonacci", methods=["GET", "POST"])
def fibonacci():
    message = ""
    visible_sequence = []
    # Шинэ бодлого үүсгэх
    if "fib_full_seq" not in session or request.method == "POST" and "new_puzzle" in request.form:
        length = random.randint(5, 8)  # 5~8 урттай
        seq = generate_fib_sequence(length + 1)  # нэгийг илүү гаргаж авах
        session["fib_full_seq"] = seq
        session["fib_answer"] = seq[-1]

    seq = session.get("fib_full_seq", generate_fib_sequence(6))
    visible_sequence = seq[:-1]

    if request.method == "POST" and "new_puzzle" not in request.form:
        guess = request.form.get("guess")
        if guess:
            try:
                guess_int = int(guess)
                correct = session.get("fib_answer")
                if guess_int == correct:
                    message = f"Зөв байна! Хариу нь {correct}! 🎉"
                else:
                    message = f"Буруу байна 😢. Зөв хариу нь {correct}."
            except ValueError:
                message = "Зөвхөн тоо оруулна уу!"

    return render_template(
        "fibonacci.html",
        sequence=visible_sequence,
        message=message
    )


# ------ 5. Төөрдөг байшин (Maze) ------
# Энгийн 5x5 maze
MAZE_MAP = [
    "S....",
    ".###.",
    ".#.#.",
    ".#E#.",
    ".....",
]

# S – эхлэл, E – гарах хаалга, . – зам, # – ханa


def find_start():
    for y, row in enumerate(MAZE_MAP):
        for x, cell in enumerate(row):
            if cell == "S":
                return x, y
    return 0, 0


@app.route("/maze", methods=["GET", "POST"])
def maze():
    if "maze_pos" not in session:
        session["maze_pos"] = list(find_start())
        session["maze_message"] = "Төөрдөг байшингаас гарч чадна уу? 🚶‍♂️"

    x, y = session["maze_pos"]
    maze_message = session.get("maze_message", "")

    if request.method == "POST":
        if "reset" in request.form:
            session["maze_pos"] = list(find_start())
            session["maze_message"] = "Шинэ аялал эхэллээ! 🌟"
            return redirect(url_for("maze"))

        move = request.form.get("move")
        dx, dy = 0, 0
        if move == "up":
            dy = -1
        elif move == "down":
            dy = 1
        elif move == "left":
            dx = -1
        elif move == "right":
            dx = 1

        new_x = x + dx
        new_y = y + dy

        # хил шалгах
        if 0 <= new_y < len(MAZE_MAP) and 0 <= new_x < len(MAZE_MAP[0]):
            target_cell = MAZE_MAP[new_y][new_x]
            if target_cell != "#":
                x, y = new_x, new_y
                if target_cell == "E":
                    maze_message = "Гарах хаалганд хүрлээ! Баяр хүргэе! 🏁"
                else:
                    maze_message = "Урагшаа! Сайн байна! 💪"
            else:
                maze_message = "Хана байна! Өөр зам хай! 🧱"
        else:
            maze_message = "Тэнд гарах боломжгүй ээ! 😅"

        session["maze_pos"] = [x, y]
        session["maze_message"] = maze_message

    # Maze-г харагдуулах matrix
    display_maze = []
    for row_y, row in enumerate(MAZE_MAP):
        display_row = []
        for col_x, cell in enumerate(row):
            if [col_x, row_y] == [x, y]:
                display_row.append("P")  # Player
            else:
                display_row.append(cell)
        display_maze.append(display_row)

    return render_template(
        "maze.html",
        maze=display_maze,
        message=maze_message
    )


if __name__ == "__main__":
    app.run(debug=True)
