import os
from flask import Flask
from flask_login import LoginManager

login_manager = LoginManager()

def create_app():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    app = Flask(__name__, template_folder=os.path.join(base_dir, 'templates'))
    
    app.secret_key = 'your-secret-key-change-this-in-production'
    
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    
    @login_manager.user_loader
    def load_user(user_id):
        from app.models.user_model import get_user, User
        user = get_user(int(user_id))
        if user:
            return User(user[0], user[1], user[2], user[3])
        return None
    
    from app.routes.user_routes import user_bp
    from app.routes.auth_routes import auth_bp
    from app.routes.item_routes import item_bp
    from app.routes.customer_routes import customer_bp
    from app.routes.request_routes import request_bp
    app.register_blueprint(user_bp, url_prefix='/crud_py')
    app.register_blueprint(auth_bp, url_prefix='/crud_py')
    app.register_blueprint(item_bp, url_prefix='/crud_py')
    app.register_blueprint(customer_bp, url_prefix='/crud_py')
    app.register_blueprint(request_bp, url_prefix='/crud_py')
    
    return app