from flask_sqlalchemy import SQLAlchemy
from google.cloud.sql.connector import Connector
import sqlalchemy

db = SQLAlchemy()

def init_db(app):
    def getconn():
        connector = Connector()
        conn = connector.connect(
            app.config['CLOUD_SQL_CONNECTION_NAME'],
            'pymysql',
            user=app.config['DB_USER'],
            password=app.config['DB_PASS'],
            db=app.config['DB_NAME']
        )
        return conn

    app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://'
    app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
        'creator': getconn
    }
    db.init_app(app)