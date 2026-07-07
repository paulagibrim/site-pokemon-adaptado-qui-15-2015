from flask import Flask, render_template, request, redirect, session
import random
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.secret_key = 'top_secret_2015'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///pokedex.db'
db = SQLAlchemy(app)

class Personagem(db.Model): # <- Faz o codigo entender que é tabela
    id    = db.Column(db.Integer, primary_key=True)
    nome  = db.Column(db.String(100), nullable=False)
    cor   = db.Column(db.String(20),  nullable=False)
    hp    = db.Column(db.String(7),  nullable=False)
    img   = db.Column(db.String(1000), nullable=False)
    atk1  = db.Column(db.String(100), nullable=False)
    dano1 = db.Column(db.String(20),  nullable=False)
    atk2  = db.Column(db.String(100), nullable=False)
    dano2 = db.Column(db.String(20),  nullable=False)
    desc  = db.Column(db.Text,         nullable=False)
    id_dono = db.Column(db.Integer, nullable=False)

class Usuario(db.Model):
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user = db.Column(db.String(20), nullable=False)
    password = db.Column(db.String(30), nullable=False)


# Criamos aqui a nossa mochila (que são os personagens cadastrados).
# Cada vez que cadastrarmos um novo personagem, vamos adicionar aqui.

@app.route('/')
def home():  # put application's code here
    # return render_template('home.html')
    redirect('/login')

@app.route('/cadastro')
def cadastro():
    return render_template('cadastro.html')

@app.route('/novo', methods=['POST'])
def novo():
    novo_personagem = Personagem(
        nome=request.form['nome'],
        cor=request.form['cor'],  
        hp=request.form['hp'],
        img=request.form['url'],
        atk1=request.form['ataque1'], dano1=request.form['dano1'],
        atk2=request.form['ataque2'], dano2=request.form['dano2'],
        desc=request.form['descricao'],
        id_dono = session['usuario_user']
    )

    db.session.add(novo_personagem)
    db.session.commit()

    return render_template('card.html',
                           personagem=novo_personagem,
                           mensagem_sucesso="✨ Carta adicionada à sua coleção com sucesso! ✨"
                           )

@app.route('/colecao')
def colecao():
    dados_db = Personagem.query.all()
    return render_template('colecao.html', lista_pokemons=dados_db)

@app.route("/personagem/<int:id>")
def personagem(id):
    # Mantivemos a rota original fixa do Pikachu como exemplo didático
    personagem_exemplo = Personagem.query.get(id)

    return render_template('card.html', personagem=personagem_exemplo)

@app.route('/cadastro_usuario', methods = ['GET','POST'])
def cadastrar_usuario():
    if request.method == 'POST':
        user = request.form['user']
        senha = request.form['senha']

        novo_usuario = Usuario(user=user, password=senha)

        db.session.add(novo_usuario)
        db.session.commit()
    
        return redirect('/login')
    
    else:
        return render_template('cadastro_usuario.html')

@app.route('/login', methods = ['GET', 'POST'])
def login():
    erro = ''
    if request.method == 'POST':
        user_form = request.form['user']
        senha_form = request.form['senha']

        usuarios_db = Usuario.query.all()
        for usuario in usuarios_db:
            if user_form == usuario.user and senha_form == usuario.senha:
                session['usuario_user'] = usuario.user   # salva na session
                return redirect('/colecao')

        erro = 'Usuário ou senha incorretos'
        return render_template('login.html', erro=erro)
    else:
        return render_template('login.html')

@app.route('/achei')
def achei_um_pokemon():
    todos = Personagem.query.all()

    # if todos:
    #     achei_esse = random.choice(todos) 
    # else: 
    #     achei_esse = None

    # Que pode ser resumido para:
    achei_esse = random.choice(todos) if todos else None


    return render_template('achei.html', personagem_sorteado=achei_esse)



with app.app_context():
    db.create_all() # cria o pokedex.db e todas as tabelas

    if Personagem.query.count() == 0:
        iniciais = [
            Personagem(
                nome='Pikachu', 
                cor='#f1c40f', 
                hp='⚡ 70 HP',
                img='https://sm.ign.com/ign_br/screenshot/default/fotojet-2024-03-08t101121308_wexc.jpg',
                atk1='Choque do Trovão', 
                dano1='90',
                atk2='Relâmpago', 
                dano2='30',
                desc='Pikachu armazena energia elétrica em suas bochechas.',
                id_dono = -1
            ),
            Personagem(
                nome='Charmander', 
                cor='#e67e22', 
                hp='🔥 60 HP',
                img='https://assets.pokemon.com/assets/cms2/img/pokedex/full/004.png',
                atk1='Arranhão', 
                dano1='40',
                atk2='Lança-Chamas', 
                dano2='80',
                desc='A chama na ponta de sua cauda indica como ele está se sentindo.',
                id_dono = -1
            )
        ]

        db.session.add_all(iniciais)
        db.session.commit()

if __name__ == '__main__':
    app.run(debug=True)
