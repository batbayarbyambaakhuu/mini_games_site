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

        # 👉 POST дууссаны дараа үргэлж redirect хийе:
        return redirect(url_for("maze"))

    # GET үед maze-г зурна
    x, y = session["maze_pos"]
    display_maze = []
    for row_y, row in enumerate(MAZE_MAP):
        display_row = []
        for col_x, cell in enumerate(row):
            if [col_x, row_y] == [x, y]:
                display_row.append("P")
            else:
                display_row.append(cell)
        display_maze.append(display_row)

    return render_template(
        "maze.html",
        maze=display_maze,
        message=session.get("maze_message", "")
    )
