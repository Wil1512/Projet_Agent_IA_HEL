from flask import Flask, render_template, request
from flask import session
from controllers.main_controller import MainController
import csv



app = Flask(
    __name__,
    template_folder='views/templates',
    static_folder='views/static'
)

app.secret_key = "secret123"

ctrl = MainController()

# SESSION INIT
def init_session():
    # Init session si vide 
    if "history" not in session: 
        session["history"] = { 
            "hel": [], 
            "ollama": [], 
            "orchestreur": [] }
        
    if "current_mode" not in session: 
        session["current_mode"] = "orchestreur"

# HOME
        
@app.route('/')
def home():

    init_session()
    
    current_mode = session["current_mode"]
    
    return render_template(
        'index.html',
        history=session["history"][current_mode], 
        mode=current_mode
    )

# ASK

@app.route('/ask', methods=['POST'])
def ask():

    init_session()

    user_query = request.form.get("query", "").strip()
    #mode = request.form.get('mode', 'orchestreur')


    # Sécurisation mode
    mode_map = {
        "principal": "hel",
        "ollama": "ollama",
        "orchestreur": "orchestreur"
    }

    mode = mode_map.get(
        request.form.get("mode"),
        "orchestreur"
    )

    # Changement d’agent sans suppression historique
    session["current_mode"] = mode


    # SI PAS DE QUESTION = juste changer d'agent
    if not user_query:

        return render_template(
            "index.html",
            history=session["history"][mode],
            mode=mode
        )

    result = ctrl.orchestrate(user_query, mode)

    # ajout historique
    session["history"][mode].append({
        "question": user_query,
        "answer": result["answer"],
        "agent": result["agent"]
    })

    session.modified = True

    return render_template(
        'index.html',
        history=session["history"][mode],
        mode=mode
    )

# RESET

@app.route('/reset', methods=['POST'])
def reset():
    init_session()
    mode = session["current_mode"]
    #mode = session.get("current_mode", "orchestreur")
    session["history"][mode] = []
    session.modified = True

    return render_template(
        'index.html',
        history=[],
        mode=mode
    )



@app.route('/admin')
def admin():
    logs = []

    try:
        with open('data/logs.csv', 'r', encoding='utf-8') as f:
            reader = csv.reader(f)

            next(reader, None)  # skip header

            for row in reader:
                if len(row) >= 4:
                    logs.append(row)

    except FileNotFoundError:
        pass

    return render_template('admin.html', logs=list(reversed(logs)))


if __name__ == '__main__':
    app.run(debug=True, port=5000)
