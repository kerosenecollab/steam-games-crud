from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///games.db'
app.config['SECRET_KEY'] = 'steam-games-secret-key-2024'
db = SQLAlchemy(app)


class Game(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False)
    year = db.Column(db.Integer, nullable=False)


@app.route('/')
def index():
    games = Game.query.order_by(Game.year, Game.name, Game.id).all()
    return render_template('index.html', games=games)


@app.route('/create', methods=['POST', 'GET'])
def create():
    if request.method == 'POST':
        name = request.form['name']
        year = request.form['year']

        if not name or not year:
            flash('Все поля должны быть заполнены.', 'error')
            return render_template('create.html', name=name, year=year, title='Добавить новую игру')

        try:
            year = int(year)
        except ValueError:
            flash('Год должен быть числом.', 'error')
            return render_template('create.html', name=name, year=year, title='Добавить новую игру')

        if year < 1970 or year > 2026:
            flash('Год должен быть не меньше 1970 и не больше 2026', 'error')
            return render_template('create.html', name=name, year=year, title='Добавить новую игру')

        game = Game(name=name, year=year)
        db.session.add(game)
        db.session.commit()
        flash(f'Игра "{name}" успешно добавлена!', 'success')
        return redirect(url_for('index'))

    return render_template('create.html', title='Добавить новую игру')


@app.route('/edit/<int:id>', methods=['POST', 'GET'])
def edit(id):
    game = Game.query.get_or_404(id)

    if request.method == 'POST':
        name = request.form['name']
        year = request.form['year']

        if not name or not year:
            flash('Все поля должны быть заполнены.', 'error')
            return render_template('create.html', game=game, title=f'Редактирование: {game.name}')

        try:
            year = int(year)
        except ValueError:
            flash('Год должен быть числом.', 'error')
            return render_template('create.html', game=game, title=f'Редактирование: {game.name}')

        if year < 1970 or year > 2026:
            flash('Год должен быть не меньше 1970 и не больше 2026', 'error')
            return render_template('create.html', game=game, title=f'Редактирование: {game.name}')

        game.name = name
        game.year = year
        db.session.commit()
        flash(f'Игра "{name}" успешно обновлена!', 'success')
        return redirect(url_for('index'))

    return render_template('edit.html', game=game, title=f'Редактирование: {game.name}')


@app.route('/delete/<int:id>', methods=['POST'])
def delete(id):
    game = Game.query.get_or_404(id)
    name = game.name
    db.session.delete(game)
    db.session.commit()
    flash(f'Игра "{name}" удалена.', 'error')
    return redirect(url_for('index'))


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)