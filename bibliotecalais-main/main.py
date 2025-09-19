from flask import Flask,render_template, request, flash, url_for, redirect, session
import fdb

app = Flask(__name__)
app.config['SECRET_KEY'] = 'bancodedadoslegal'

host = 'localhost'
database = r'C:\Users\Aluno\Downloads\BANCO.FDB'
user = 'sysdba'
password = 'sysdba'

con = fdb.connect(host = host, database = database, user = user, password = password)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/livros')
def listar_livros():
    cursor = con.cursor()
    cursor.execute("SELECT id_livro, titulo, autor, ano_publicacao FROM LIVRO")
    livros = cursor.fetchall()
    cursor.close()
    return render_template('livros.html', livros=livros)

@app.route('/novo')
def novo():
    return render_template('novo.html', titulo ='Novo Livro')

@app.route('/criar', methods=['POST'])
def criar():
    titulo = request.form['titulo']
    autor = request.form['autor']
    ano_publicacao = request.form['ano_publicacao']

    cursor = con.cursor()
    try:
        cursor.execute("SELECT 1 FROM LIVRO WHERE LIVRO.TITULO = ?", (titulo,))
        if cursor.fetchone():
            flash("Erro: Livro já cadastrado!")
            return redirect(url_for('novo'))
        cursor.execute("INSERT INTO LIVRO(titulo,autor, ano_publicacao) values (?,?,?)",
                       (titulo, autor, ano_publicacao))

        con.commit()
    finally:
        cursor.close()
    flash("Livro cadastrado com sucesso!")
    return redirect(url_for('index'))

@app.route('/atualizar')
def atualizar():
    if "id_usuario" not in session:
        flash("Você precisa estar logado para acessar essa página.", "erro")
        return redirect(url_for('login'))
    return render_template('editar.html', titulo='Editar Livro')

@app.route('/editar/<int:id>', methods=['GET', 'POST'])
def editar(id):
    if "id_usuario" not in session:
        flash("Você precisa estar logado para acessar essa página.", "erro")
        return redirect(url_for('login'))
    cursor= con.cursor()
    cursor.execute("select id_livro, titulo, autor, ano_publicacao from livro where id_livro = ?", (id,))
    livro = cursor.fetchone()

    if not livro:
        cursor.close()
        flash("Livro não encontrado")
        return redirect(url_for('index'))

    if request.method == 'POST':
        titulo = request.form['titulo']
        autor = request.form['autor']
        ano_publicacao = request.form['ano_publicacao']

        cursor.execute("update livro set titulo = ?,  autor = ?, ano_publicacao =? where id_livro = ? ",
                       (titulo, autor, ano_publicacao, id))

        con.commit()
        flash("Livro cadastrado com sucesso")
        return redirect(url_for('index'))

    cursor.close()
    return render_template('editar.html', livro=livro, titulo='Editar Livro')

@app.route('/deletar/<int:id>', methods=['POST'])
def deletar(id):
    cursor = con.cursor()
    try:
        cursor.execute('DELETE FROM livro WHERE id_livro = ?', (id,))
        if cursor.rowcount == 0:
            flash('Livro não encontrado.', 'error')
        else:
            con.commit()
            flash('Livro excluído com sucesso!', 'success')
    except Exception as e:
        con.rollback()
        flash('Erro ao excluir o livro.', 'error')
        print(e)
    finally:
        cursor.close()
    return redirect(url_for('index'))



@app.route('/cadastrar', methods=['GET', 'POST'])
def cadastro():
    if request.method == 'POST':
        nome = request.form['nome']
        email = request.form['email']
        senha = request.form['senha']

        cursor = con.cursor()
        try:
            cursor.execute("SELECT 1 FROM USUARIO WHERE email = ?", (email,))
            if cursor.fetchone():
                flash('Email já cadastrado!')
                return redirect(url_for('cadastro'))

            cursor.execute("INSERT INTO USUARIO (nome, email, senha) VALUES (?, ?, ?)", (nome, email, senha))
            con.commit()
        finally:
            cursor.close()

        flash('Usuário cadastrado com sucesso!')
        return redirect(url_for('login'))

    return render_template('cadastrar.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        senha = request.form['senha']

        cursor = con.cursor()
        cursor.execute("SELECT id_usuario, nome, senha FROM USUARIO WHERE email = ? AND senha = ?", (email, senha))
        usuario = cursor.fetchone()
        cursor.close()

        if usuario:
            flash(f"Bem-vindo!")
            session["id_usuario"]= usuario[0]
            return redirect(url_for('usuario', id=usuario[0]))

        else:
            flash("Email ou senha incorretos")
            return redirect(url_for('login'))

    return render_template('login.html')

@app.route('/usuario/<int:id>', methods=["GET"])
def usuario(id):
    cursor = con.cursor()

    cursor.execute("SELECT id_usuario, nome, email FROM USUARIO WHERE id_usuario = ?", (id,))
    usuario = cursor.fetchone()


    cursor.execute("SELECT id_livro, titulo, autor, ano_publicacao FROM LIVRO")
    livros = cursor.fetchall()

    cursor.close()
    if usuario:
        return render_template('usuario.html', usuario=usuario, livros=livros)
    else:
        flash("Usuário não encontrado")
        return redirect(url_for('index'))


@app.route('/editar_usuario/<int:id>', methods=["GET", "POST"])
def editar_usuario(id):
    cursor = con.cursor()
    try:
        if request.method == "GET":
            cursor.execute("SELECT id_usuario, nome, email FROM USUARIO WHERE id_usuario = ?", (id,))
            usuario = cursor.fetchone()
            if usuario:
                return render_template("editar_usuario.html", usuario=usuario)
            else:
                flash("Usuário não encontrado")
                return redirect(url_for('listar_usuarios'))

        nome = request.form.get('nome')
        email = request.form.get('email')
        senha = request.form.get('senha')

        if not nome or not email or not senha:
            flash('Todos os campos são obrigatórios!')
            return redirect(url_for('editar_usuario', id=id))

        cursor.execute(
            "UPDATE USUARIO SET nome = ?, email = ?, senha = ? WHERE id_usuario = ?",
            (nome, email, senha, id)
        )
        con.commit()
        flash('Usuário editado com sucesso!')
        return redirect(url_for('usuario', id=id))  # Certifique-se que essa rota existe

    except Exception as e:
        print(f"Erro ao editar usuário: {e}")  # Útil para debug
        flash('Houve um erro ao editar o usuário!')
        return redirect(url_for('editar_usuario', id=id))

    finally:
        cursor.close()


@app.route('/usuarios')
def listar_usuarios():
    cursor = con.cursor()
    cursor.execute("SELECT id_usuario, nome, email FROM USUARIO")
    usuarios = cursor.fetchall()
    cursor.close()
    return render_template('usuarios.html', usuarios=usuarios)

@app.route('/deletar_usuario/<int:id>', methods=['POST'])
def deletar_usuario(id):
    cursor = con.cursor()
    try:
        cursor.execute("DELETE FROM USUARIO WHERE id_usuario = ?", (id,))
        con.commit()
        flash('Usuário excluído com sucesso!')
    except:
        flash('Erro ao excluir usuário.')
    finally:
        cursor.close()
    return redirect(url_for('listar_usuarios'))


if __name__ == '__main__':
    app.run(debug=True)
