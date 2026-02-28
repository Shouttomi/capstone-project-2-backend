# Simple management commands: init-db
from models import db
from app import app
import click

@click.group()
def cli():
    pass

@cli.command('init-db')
def init_db():
    with app.app_context():
        db.create_all()
        print('Database initialized.')

if __name__ == '__main__':
    cli()
