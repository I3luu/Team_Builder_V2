from flask import Flask, render_template, request, redirect, url_for, flash
import requests
import json
import os

app = Flask(__name__)
app.secret_key = "pokemonteamsecret"

team = []


def save_team():
    with open("team.json", "w") as file:
        json.dump(team, file, indent=4)


def load_team():
    global team
    if os.path.exists("team.json"):
        with open("team.json", "r") as file:
            team = json.load(file)
    else:
        team = []


def get_pokemon_data(name):
    url = f"https://pokeapi.co/api/v2/pokemon/{name.lower()}"
    response = requests.get(url)

    if response.status_code != 200:
        return None

    data = response.json()

    pokemon = {
        "name": data["name"].title(),
        "id": data["id"],
        "types": [t["type"]["name"].title() for t in data["types"]],
        "stats": {s["stat"]["name"].title(): s["base_stat"] for s in data["stats"]},
        "sprite": data["sprites"]["front_default"]
    }

    return pokemon


@app.route("/", methods=["GET", "POST"])
def home():
    pokemon = None
    error = None

    if request.method == "POST":
        name = request.form.get("pokemon_name", "").strip()

        if name:
            pokemon = get_pokemon_data(name)
            if pokemon is None:
                error = "Pokemon not found. Try another name."

    return render_template("home.html", pokemon=pokemon, error=error, team=team)


@app.route("/add", methods=["POST"])
def add_to_team():
    name = request.form.get("pokemon_name", "").strip()

    if not name:
        flash("Please enter a Pokemon name.", "warning")
        return redirect(url_for("home"))

    if len(team) >= 6:
        flash("Your team is already full.", "warning")
        return redirect(url_for("view_team"))

    pokemon = get_pokemon_data(name)

    if pokemon is None:
        flash("Pokemon not found.", "error")
        return redirect(url_for("home"))

    already_on_team = any(member["name"].lower() == pokemon["name"].lower() for member in team)

    if already_on_team:
        flash(f"{pokemon['name']} is already on your team.", "warning")
        return redirect(url_for("view_team"))

    team.append(pokemon)
    save_team()
    flash(f"{pokemon['name']} was added to your team.", "success")
    return redirect(url_for("view_team"))


@app.route("/team")
def view_team():
    return render_template("team.html", team=team)


@app.route("/remove/<name>", methods=["POST"])
def remove_from_team(name):
    global team

    before_count = len(team)
    team = [member for member in team if member["name"].lower() != name.lower()]
    after_count = len(team)

    save_team()

    if after_count < before_count:
        flash(f"{name.title()} was removed from your team.", "success")
    else:
        flash("Pokemon was not found on your team.", "error")

    return redirect(url_for("view_team"))


@app.route("/clear", methods=["POST"])
def clear_team():
    if team:
        team.clear()
        save_team()
        flash("Your team has been cleared.", "success")
    else:
        flash("Your team is already empty.", "warning")

    return redirect(url_for("view_team"))


@app.route("/compare", methods=["GET", "POST"])
def compare():
    pokemon1 = None
    pokemon2 = None

    if request.method == "POST":
        name1 = request.form.get("pokemon1", "").strip()
        name2 = request.form.get("pokemon2", "").strip()

        if not name1 or not name2:
            flash("Please enter two Pokemon names to compare.", "warning")
            return redirect(url_for("compare"))

        pokemon1 = get_pokemon_data(name1)
        pokemon2 = get_pokemon_data(name2)

        if pokemon1 is None or pokemon2 is None:
            flash("One or both Pokemon were not found.", "error")
            return redirect(url_for("compare"))

    return render_template("compare.html", pokemon1=pokemon1, pokemon2=pokemon2)


load_team()

if __name__ == "__main__":
    app.run(debug=True)