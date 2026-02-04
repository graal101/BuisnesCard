#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Business card website for study and practice."""
from flask import Flask, render_template, request
from flask_admin import Admin
from flask_admin.contrib.sqla import ModelView
#from flask_bootstrap import Bootstrap
import ipaddress

from models import Guests, db

def forbidden(ip1: str) -> bool:
    """
    Проверяет, принадлежит ли указанный IP-адрес к запрещенному диапазону.

    Параметры:
     ip (str): IP-адрес в строковом формате, который нужно проверить.

    Возвращает:
     bool: False, если IP-адрес принадлежит к запрещенному диапазону, иначе True.
    """
    tpl_fbd = ( '79.137.156.0/24',
                '79.137.143.0/24',
                '95.163.144.0/24',
                '89.208.31.0/24', 
                '79.137.130.0/24',
                '79.137.138.0/24',
                '79.137.151.0/24',
                '79.137.142.0/24',
                )
    tpl_fbd_one = ( '95.163.144.228', )
    for i in tpl_fbd:
        network = ipaddress.ip_network(i)
        if ipaddress.ip_address(ip1) in network:
            return False
    if ip1 in tpl_fbd_one:
        return False
    
    return True
    
    
# app = Flask(__name__)
app = Flask(__name__, static_folder='assets')  # Переводим статик/ на ассетс/
app.config['SECRET_KEY'] = 'uououo'  # Установи уникальный секретный ключ для админки
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///visitors.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False  # Избежать ворнингов
db.init_app(app)

admin = Admin(app, name='Посетители')
admin.add_view(ModelView(Guests, db.session, name='Заглянувшие'))

@app.route('/')
@app.route('/index')
def home():
    """Home page."""
    mip = request.headers.get('X-Real-IP')
    mip = ('127.0.0.1' if mip == None else mip)
    print(f'My IP = {mip}')
    with app.app_context():
        db.create_all()
        new_entry = Guests(
            ip = mip,
            user_agent=request.user_agent.string
        )
        db.session.add(new_entry)
        db.session.commit()
    
    if not forbidden(mip):
        return render_template('forbiden.html')
    
    return render_template('starter-page.html')


if __name__ == '__main__':
    app.run(debug=True)
