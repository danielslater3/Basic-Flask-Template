from flask import *
import sys
import logging

#---CONFIGURE APP---------------------------------------------------
app = Flask(__name__)
app.secret_key = 'change-me-to-a-secret-key'
logging.basicConfig(filename='logs/flask.log', level=logging.INFO)
sys.tracebacklimit = 10

#---VIEW FUNCTIONS----------------------------------------------------
@app.route('/')
def index():
    app.logger.info("Home")
    return "Digi"

@app.route('/login')
def login():
    app.logger.info("Login")
    session['permission'] = 'admin'  # Set permission to admin for demonstration
    return "Login"

@app.route('/logout')
def logout():
    session.clear()
    app.logger.info("Logout")
    return "Logged out"

@app.route('/register')
def register():
    app.logger.info("Register")
    return "Register"

@app.route('/set_permission/<permission>')
def set_permission(permission):
    session['permission'] = permission
    app.logger.info(f"Permission set to {permission}")
    return f"Permission set to {permission}"

@app.route('/home')
def home():
    if session.get('permission') == 'admin':
        app.logger.info("Admin home")
        return "all glory to the administrator!"

    app.logger.info("Home")
    return "Home"

@app.route('/admin')
def admin():
    app.logger.info("Admin")
    return "Admin"

#main method called web server application
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True) #runs a local server on port 5000
