# auth_handler.py
from flask import session, flash
import os
import json
from app.company.db_main import DBMain
import bcrypt

class AuthHandler:
    @staticmethod
    def authenticate_user(username, password):
        db = DBMain()
        user = db.get_user(username)
        
        if user and bcrypt.checkpw(password.encode('utf-8'), user['password'].encode('utf-8')):
            session['username'] = username
            session['id_empresa'] = user['id_empresa']
            session.permanent = True
            AuthHandler.load_empresa_data(user['id_empresa'])
            return True
        
        flash('Usuario o contraseña incorrectos')
        return False

    @staticmethod
    def load_empresa_data(empresa_id):
        empresa_file = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'db_config', f'db_empresa_{empresa_id}.json'))
        with open(empresa_file, 'r') as file:
            empresa_data = json.load(file)
            session['empresa_data'] = empresa_data