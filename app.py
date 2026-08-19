from flask import *
import sys
import logging
from interfaces.databaseinterface import Database
from interfaces.hashing import hash_password, check_password

#---CONFIGURE APP---------------------------------------------------
app = Flask(__name__)
app.config['SECRET_KEY'] = 'mysecretkey'
logging.basicConfig(filename='logs/flask.log', level=logging.INFO)
sys.tracebacklimit = 10
DATABASE = Database('database/test.db', log=app.logger)

def require_permission(required_permission):
    """Return a redirect when a user cannot access a role-only page."""
    if 'userid' not in session:
        flash('Please log in to continue.', 'danger')
        return redirect(url_for('login'))

    if session.get('permission') != required_permission:
        flash('You do not have permission to view that page.', 'danger')
        return redirect(url_for('home'))

    return None

#---VIEW FUNCTIONS----------------------------------------------------
@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'GET' and 'userid' in session:
        return redirect(url_for('home'))

    message = "Please login to continue."
    if request.method == 'POST':
        email = (request.form.get('email') or '').strip().lower() #name of the input
        password = request.form.get('password') or '' #name of input

        if not email or not password:
            message = "Please enter your email and password."
        else:
            results = DATABASE.ViewQuery(
                '''SELECT userid, firstname, lastname, email, passwordhash,
                          permission, status
                   FROM users
                   WHERE email = ?''',
                (email,)
            )

            if results and check_password(results[0]['passwordhash'], password):
                user = results[0]
                if user['status'] != 'active':
                    message = "This account has been deactivated."
                else:
                    session.clear()
                    session['userid'] = user['userid']
                    session['firstname'] = user['firstname']
                    session['permission'] = user['permission']
                    DATABASE.ModifyQuery(
                        'UPDATE users SET lastaccess = CURRENT_TIMESTAMP WHERE userid = ?',
                        (user['userid'],)
                    )
                    app.logger.info("Login: user %s", user['userid'])
                    return redirect(url_for('home'))
            else:
                message = "Invalid email or password. Please try again."

    app.logger.info("Login")
    return render_template('login.html', message=message, email=request.form.get('email', ''))

@app.route('/logout')
def logout():
    app.logger.info("Logout")
    session.clear()
    flash('You have been logged out.', 'success')
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == "POST":
        email = (request.form.get('email') or '').strip().lower()
        password = request.form.get('password') or ''
        firstname = (request.form.get('firstname') or '').strip()
        lastname = (request.form.get('lastname') or '').strip()
        confirm_password = request.form.get('confirm_password') or ''
        permission = request.form.get('permission') or ''

        if not all((firstname, lastname, email, password, confirm_password, permission)):
            message = "Please complete every field."
            return render_template('register.html', message=message)

        if permission not in ('client', 'provider'):
            message = "Please choose a valid account type."
            return render_template('register.html', message=message)

        if password != confirm_password:
            message = "Passwords do not match. Please try again."
            return render_template('register.html', message=message)

        password_hash = hash_password(password)
        created = DATABASE.ModifyQuery(
            '''INSERT INTO users
               (email, passwordhash, firstname, lastname, permission)
               VALUES (?, ?, ?, ?, ?)''',
            (email, password_hash, firstname, lastname, permission)
        )
        if created:
            flash('Your account has been created. Please log in.', 'success')
            return redirect(url_for('login'))

        message = "Unable to create account. The email may already be registered."
        return render_template('register.html', message=message)

    app.logger.info("Register")
    return render_template('register.html')

@app.route('/home')
def home():
    if 'userid' not in session:
        flash('Please log in to continue.', 'danger')
        return redirect(url_for('login'))

    home_pages = {
        'client': 'client_home',
        'provider': 'provider_home',
        'admin': 'admin',
    }
    endpoint = home_pages.get(session.get('permission'))
    if endpoint:
        return redirect(url_for(endpoint))

    session.clear()
    flash('Your account does not have a valid permission.', 'danger')
    return redirect(url_for('login'))


@app.route('/client')
def client_home():
    denied = require_permission('client')
    if denied:
        return denied
    app.logger.info("Client home")
    return render_template('client_home.html')


@app.route('/provider')
def provider_home():
    denied = require_permission('provider')
    if denied:
        return denied
    app.logger.info("Provider home")
    return render_template('provider_home.html')

@app.route('/admin')
def admin():
    denied = require_permission('admin')
    if denied:
        return denied
    app.logger.info("Admin home")
    return render_template('admin_home.html')

#main method called web server application
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=True) #runs a local server on port 5001
