# Final Project Report

* Student Name: Parker McKillop
* Github Username: pem2k
* Semester: Fall 2025
* Course: CS5001

## Description

My project involved building a hosted full stack direct messaging app with proper authentication and real time messaging functionality. I thought this project would be interesting because in the past I've primarily built simple CRUD apps with MySQL or MongoDB, and express, react, and node.js. I took the opportunity to dive into flask and translate my previous knowledge into a new stack. I also thought that working with websockets would be useful for future products, and would give me insight into how systems that require real time communication and monitoring function. Due to the scope and tools used in this course, I am submitting the backend portion of this project, and am planning future improvements to UI and functionality.

## Key Features

This project includes a fully hosted direct messaging app built on a flask backend with real time messaging through websockets. It supports secure user authentication, persistent data storage, and data validation via the Pydantic library. The front end is built with react, and comprehensive unit testing ensures the application behaves as intended.

## Guide

* Note: For functionality testing, please login in your normal browser with the following demo account credentials: (alice, password123). Then, open an incognito window in your browser, navigate to the site, and login to the following demo account: (bob, password123). With both user accounts up, you can review message history and live messaging functionality on the site. You are welcome to use custom accounts to test functionality, but the demo accounts will allow you to skip account setup and contain a pre-seeded message history. 

1. To run the project, navigate to https://pem2k-messenger.netlify.app/./

2. From the landing login page, select "NEED AN ACCOUNT? REGISTER"

    ![Login Page](read_me_media/login.png)

3. Register for the site by providing a username and password, and selecting "register"
4. You will be returned to the login page after registration, enter the username and password you created, and select "login"
5. Once logged in, select a user from the left hand panel to opening a direct chat page with that user.

    ![Home Page](read_me_media/logged_in.png)

6. On the messaging page, type your message into the field at the bottom of the page, and hit enter or click "send" to send the message.

    ![Chat Page](read_me_media/chat_page.png)

7. Now that the message has been sent, the message will be saved and added to the saved thread. The user that was sent the message can review their account and verify the message has been received.

    ![Chat Page 2](read_me_media/chat_page_2.png)

8. Once your messages have been sent and receive, click the back arrow in the top left of the page. Then, from the upper right hand corner, select "logout", at which point you will be returned to the login page.

    ![logout screenshot](read_me_media/logout.png)

## Installation Instructions

Please follow the below instructions to run the front end of the app locally:

1. Clone the front end repository from https://github.com/pem2k/finalproject-pem2k-frontend

2. Download the npm CLI tool from https://docs.npmjs.com/downloading-and-installing-node-js-and-npm

3. Note: If you are on Windows, it is highly recommended to create a file in the root of the project directory titled ".env". Include the below line in the file, and save it. The below line disables the ESlinter. The frontend does compile without issue, but due to a Windows specific file path capitalization quirk, you may experience linter errors that prevent the front end from compiling as expected

```
DISABLE_ESLINT_PLUGIN=true
```

4. Navigate to the cloned directory in your terminal, and run "npm install" to install dependences from package.json.

5. Once complete, run the command "npm start" to run the app

6. This will open your browser to the login page of the application running on http://localhost:3000

Please follow the below instructions to run the back end of the app locally:

1. Clone the back end repository from https://github.com/pem2k/finalproject-pem2k-backend-fork

2. Navigate to the cloned directory in your terminal

3. Create a virtual environment by typing the below in your console without quotes:
	* Windows: "python -m venv venv"
	* Mac: "python3 -m venv venv"

4. Activate your virtual env by running the below without quotes:
    * Windows:"venv/scripts/activate"
    * Mac: "source venv/bin/activate"

5. You are now in your virtual environment, run "pip install -r requirements.txt" without quotes.

6. Create a file in the root of the project directory titled ".env" without quotes. Once complete, copy and paste the content of the below block into the .env file and save it

```
SECRET_KEY=This-Can-Be-Any-Uninteruppted-String-Locally
DATABASE_URL=sqlite:///messages.db
SQLALCHEMY_TRACK_MODIFICATIONS = False
```

7. Once all dependencies have been installed, run the following commands without quotes to prepare the database:
    * Windows:
        * "venv/scripts/python.exe create_db.py"
        * "venv/scripts/python.exe seed_db.py"
    * Mac:
        * "python3 create_db.py"
        * "python3 seed_db.py" 

8. The backend is now ready to run, enter the below commands without quotes to run the API; it expects to run on port 5000 locally:
    * Windows: "venv/scripts/python.exe main.py"
    * Mac: "python3 main.py"

With both environments fully setup, navigate to the web page that opened after starting the front end. At this point, the app can be fully accessed and tested locally.

## Code Review

### Root Directory

The root directory contains two files that are essential to running the application, those being [main.py](main.py) and [config.py](config.py).

[main.py](main.py) is a simple file that creates the flask app and automatically configures the port used for external communication.

```python
from app import create_app, socketio
import os

app = create_app()

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    socketio.run(app, debug=False, host='0.0.0.0', port=port)
```

[Config.py](config.py) is almost equally simple, and is used to import environment variables needed to run the application when hosted. It also handles the database connection, both locally and when hosted on Heroku. The app uses a SQLite URL by default, but if it detects a postgres URL from Heroku, it's automatically converted to "postgresql://" so SQLAlchemy can use it. The file also loads a secret key that is used to verify user sessions.

```python
import os
from dotenv import load_dotenv

load_dotenv()

SECRET_KEY = os.getenv('SECRET_KEY')
if not SECRET_KEY:
    raise ValueError("SECRET_KEY environment variable is not set")

DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///messages.db')
if DATABASE_URL.startswith('postgres://'):
    DATABASE_URL = DATABASE_URL.replace('postgres://', 'postgresql://', 1)

SQLALCHEMY_DATABASE_URI = DATABASE_URL
SQLALCHEMY_TRACK_MODIFICATIONS = os.getenv('SQLALCHEMY_TRACK_MODIFICATIONS', 'False') == 'True'
```

### Models folder
The models folder contains multiple model types, including database models for use with sqlalchemy, as well as data validation models for pydantic write validation.

[Db_models.py](db_models.py) defines two clasess that sqlalchemy translates into database tables. The user model defines that data attached to the user including their unique id, username, password hash, and account creation timestamp. The user model is referenced by the message model twice, these foreign key relationships allow tracking of which messages were sent and received by which user. This relationship is later leveraged by the files found in the [routes](appapp/routes/) folder.

```python
class User(db.Model):

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    sent_messages = db.relationship('Message', foreign_keys='Message.sender_id', backref='sender', lazy=True)
    received_messages = db.relationship('Message', foreign_keys='Message.recipient_id', backref='recipient', lazy=True)
```

[Pydantic_models.py](pydantic_models.py) is used to validate input and output data before the data is written to storage; later in the routes files, pydantic will provide validation errors if data provided by the client doesn't match the structure of the specified model. This is a high level overview of the file's function, but snippets and specifics will be provided alongside the models' corresponding API routes.

### Routes folder

The routes folder contains the majority of this project's functionality. It includes [__init__.py](app/routes/__init__.py), [auth_wrapper.py](app/routes/auth_wrapperpy), [auth.py](app/routes/auth.py), [messages.py](app/routes/messages.py), and [users.py](app/routes/users.py). At a high level, the files in this folder initialize the database and the web socket connections. They handle post requests for registration, login, and logout, get requests for messages/conversations, a list of users, as well as web socket emissions for connection, disconnection, and sending messages.

### [__init\_\_.py](app/routes/__init__.py)

As mentioned above, [__init__.py](__init.py__) is a factory pattern function to initialize an instance of the app, this allows me to provide different configurations for production and testing 

```python 
def create_app(test_config = None):

    app = Flask(__name__)
    if test_config is None:
        # Production: load from config.py
        app.config.from_object(config)
    else:
        # Testing: use provided test config
        app.config.update(test_config)
    
```

Next, I configure CORS to accept requests locally on port 3000 and from the front end's hosted domain, as the front and back end are hosted separately; by default flask will reject cross origin requests.

```python
CORS(app, 
    origins=['http://localhost:3000', 'https://pem2k-messenger.netlify.app'],
    supports_credentials=True)
```

Next, I initialize both the database and the websocket connections, allowing the same CORS connections for websockets that I did for the flask app. This is done by running the built in flask method "init_app()" on the previously defined extension objects, meaning that both the database and the websockets are initialized for this instance of the app.

```python
db = SQLAlchemy()
socketio = SocketIO()
```
```python
db.init_app(app)
socketio.init_app(
    app,
    cors_allowed_origins = ['http://localhost:3000', 'https://pem2k-messenger.netlify.app'],
    manage_session = False,
    )
```

I then register the app route blueprints, this tells flask which files to load its routes from:

```python
from .routes import auth
from .routes import messages
from .routes import users
app.register_blueprint(auth.bp)
app.register_blueprint(messages.bp)
app.register_blueprint(users.bp)
```

Then if the application is running in production, I import my socket_handlers module. When tests are run, the socket_handlers module is imported separately.

```python
if test_config == None:
    with app.app_context():
        from . import socket_handlers
```

Finally, I return the app instance.

### [auth_wrapper.py](app/routes/auth_wrapper.py)

[auth_wrapper.py](app/routes/auth_wrapper.py) contains a decorator function that's used to protect routes, that checks if the user id is stored in session. If it's not in session, it'll provide a 401 unauthorized error, and if it is, the route the decorator takes in will continue as written.

```python
from functools import wraps
from flask import jsonify, session

def login_required(route_function):
    @wraps(route_function)
    def decorated_function(*args, **kwargs):
        # Check if user_id is in session
        if 'user_id' not in session:
            return jsonify({'error': 'Login required'}), 401
        
        # User is logged in, continue to the route
        return route_function(*args, **kwargs)
    return decorated_function
```

### [auth.py](app/routes/auth.py)

[auth.py](app/routes/auth.py) contains user registration, login, and logout routes; those routes and functionality are protected by the previously discussed authentication wrapper. The file holds post routes, as other routes are simple get routes for message display in inbox, and live messaging is handled via web socket emissions.

The file begins by registering the previously discussed blueprint at the top of the file. This helps determine the url targeted in the front end axios requests, as after "/api" specific routes can be targeted via the end of the route defined in the function.

```python
bp = Blueprint('auth', __name__, url_prefix='/api')
```

In the first example, the front end axios request is sent to the "domain/api/register" endpoint, in the second example, the request is sent to the "domain/api/login" endpoint:

```python 
@bp.route('/register', methods=['POST'])
def register():
    ...
```

```python
@bp.route('/login', methods=['POST'])
def login():
    ...
```

#### register()

Both the /register and /login endpoints follow a similar pattern. They both begin with a try block that references user input against the route's corresponding pydantic model. I'll first be focusing on the /register route. Once the request is received from the browser, I unpack the response dictionary and compare it against the "UserCreate" class. If the response matches the format provided by the pydantic model, the route logic will continue, if not, I return errors.

```python
@bp.route('/register', methods=['POST'])
def register():
     try:
        # Pydantic validates and cleans input data
        validated_data = UserCreate(**request.get_json())
```

```python
class UserCreate(BaseModel):
    username: str = Field(
        min_length=3, 
        max_length=80,
    )
    password: str = Field(
        min_length=8, 
        max_length=100
    )
```

If the fields are missing or malformed in comparison to the referenced model, I raise a validation error that returns a json object with a validation failure message, alongside the full traceback of the exception; in this case, I also return the "bad request" 400 http response to the browser. In the case of any other exception, I return the exception alongside the internal server error http status code 500.

In the case of a failure in the /register route that doesn't involve initial request format, for example, if a user with the same username already exists, there's a database write failure, or a password hash failure, I roll back any attempted database commit from the current request before providing the error message.

```python
except ValidationError as exception:
        return jsonify({
            'error': 'Validation failed',
            'details': exception.errors()
        }), 400
        
    except Exception as exception:
        db.session.rollback()
        return jsonify({'error': str(exception)}), 500
```

Assuming no validation errors occur, the /register route will continue on the happy path. First, I query the database to ensure that a user with the same username as that the request provides does not exist. If the username is in use, I return a "Username already exists" error, alongside the 409 "conflict" http status code.

```python
 existing_user = User.query.filter_by(username=validated_data.username).first()
        if existing_user:
            return jsonify({'error': 'Username already exists'}), 409
```

Provided the requested username does not exist, we reference the User database model and the data from the validated request to construct a new instance of a user. I also hash the provided password with the generate_password_hash() function imported from werkzeug.security so I'm not storing passwords in plaintext.

```python
        new_user = User(
            username=validated_data.username.strip(),
            password_hash=generate_password_hash(validated_data.password)
        )
```

I then stage the newly created user for database storage, and commit the change to the database:

```python
        db.session.add(new_user)
        db.session.commit()
```

Next, I use pydantic to validate the response I return to the browser, this ensures that I do not return the entire user object, specifically the hashed password; only the user id, username, and account creation timestamp are returned. The model_config variable below allows creation of the response object from the provided SQLAlchemy object, rather than an explicit dictionary.

```python
response_data = UserResponse.model_validate(new_user)
```

```python
class UserResponse(BaseModel):
    id: int
    username: str
    created_at: Optional[datetime] = None
    
    model_config = ConfigDict(from_attributes=True)
```

Finally, once the validated response has been built, I return a success message to the browser, alongside a copy of the validated response_data object and the 201 "created" http status code.

```python
 return jsonify({
            'message': 'User created successfully',
            'user': response_data.model_dump()
        }), 201
```

#### login()

The /login route handles error catching in the same way as the /register route. The try block in the /login route begins by verifying the provided credentials against the UserLogin model. 

```python
credentials = UserLogin(**request.get_json())
```

I then query the database for the provided username. If the user doesn't exist, or if the provided password hash that is checked with the check_password_hash from werkzeug.security is incorrect, I return an invalid username or password error alongside the 401 "unauthorized" http status code. 

```python
user = User.query.filter_by(username=credentials.username).first()

if not user or not check_password_hash(user.password_hash, credentials.password):
    return jsonify({'error': 'Invalid username or password'}), 401
```

If login is successful, I add the user id to the global session object. The session object is used to verify who's logged in within the login_required auth wrapper.

```python
session['user_id'] = user.id
```

Finally, I build the validated login response using the same UserResponse model as referenced in the /register route, and return the validated response alongside the 200 "success" http status code.

```python
response = UserResponse.model_validate(user)
return jsonify({
    'message': 'Login successful',
    'user': response.model_dump()
}), 200
```

#### logout()

The last route in this file is a simple /logout route, but is worth mentioning as it's the first route in this review that's protected by the login_required decorator. This means that to logout you must be logged in, which is determined by whether or not the user id is currently stored in the session object. If the user is logged in and chooses to logout, their user id is removed from session, and I return a successful logout message alongside the 200 "success" http status code.

```python
@bp.route('/logout', methods=['POST'])
@login_required
def logout():
    session.pop('user_id', None)
    
    return jsonify({'message': 'Logout successful'}), 200
```

### [messages.py](app/routes/messages.py) and [users.py](app/routes/users.py)

I include both messages.py and users.py in the same section because they're used similarly on the front end. These are all simple get requests used to populate the front end UI. The /messages route is used to populate the view of the users inbox, the /messages/conversation/`<username>` route is used to populate message history on the live chat page, and the /users route is used to populate the list of all application users in the left panel not including the querying user.

All routes mentioned in these files are built with a similar structure. First I wrap the route in the login decorator so these endpoints can't be accessed by users that aren't logged in. I then query the database and filter the returned information if necessary. Finally, I format the response if needed, and return a copy of that response to the browser in json.

#### get_conversation()
For example, in /messages/conversation/`<username>`, I begin by targeting a username. If the account exists the route logic will continue, but if the username does not exist, I return a user not found error alongside the 404 "not found" http status code.

```python
other_user = User.query.filter_by(username=username).first()
    if not other_user:
        return jsonify({'error': 'User not found'}), 404
```

Assuming the user exists, I retrieve all messages I've sent to the target user, and all the messages the target user has sent me. I then order the messages based on the message timestamp.

```python
messages = Message.query.filter(
    db.or_(
        db.and_(Message.sender_id == user_id, Message.recipient_id == other_user.id),
        db.and_(Message.sender_id == other_user.id, Message.recipient_id == user_id)
    )
).order_by(Message.timestamp.asc()).all()
```

Finally, I build a list of message objects, and return that list to the browser side to display the full conversation in the chat page, alongside the 200 "success" http status code.

```python
conversation = []
for msg in messages:
    conversation.append({
        'id': msg.id,
        'from': msg.sender.username,
        'to': msg.recipient.username,
        'text': msg.text,
        'timestamp': msg.timestamp.isoformat(),
        'is_mine': msg.sender_id == user_id
    })
    
return jsonify({'messages': conversation}), 200
```

### [socket_handlers.py](app/routes/socket_handlers.py)

[Socket_handlers.py](app/routes/socket_handlers.py) is the most complex piece of this project, and reviewing the code written here requires contextual knowledge of what a websocket is an how it functions. In a standard REST architecture, the browser must make a request to the api, at which point the api carries out the request and returns a response. At that point the connection between the front end and back end is closed. By contrast, websockets allow a persistent connection that facilitates live updating without the overhead of additional requests and responses. Instead, the browser sends an emission to the server that listening for it, it's then routed through the server to the target user. It's very similar to a hub and spoke network architecture.

#### handle_connect()

The first handler in the file handles user connection. I manually check that the user has successfully logged in, as the login_required() decorator is written for a classic REST API; this pattern continues throughout the handlers. If the requesting user ID doesn't exist in the session object, they are disconnected from the websocket, and the function is terminated early.

```python
@socketio.on('connect')
def handle_connect():

    if 'user_id' not in session:
        print('Unauthorized connection attempt')
        disconnect()
        return False
    
```

I then use the built in flask_socketio method "join_room()", to create a room named based on the user's ID. This is the logical container that the api will target when routing messages intended for the user in question. I also add the user's ID to a list I initialized at the top of the file that's intended for future development. This will allow me to track connected users, and display an online status.

```python
    join_room(str(user_id))
    
    online_users.add(user_id)
```

Next, I include a print statement to the server console verifying the user has connected and to which socket. I recognize that this is poor practice, but I included it intentionally, as I intend to use this project for my portfolio, development will continue after I submit this as an assignment. This and other print statements found in this file will be replaced with proper logging logic.

```python
print(f'User {user_id} connected, socket ID: {request.sid}')
```

Finally, I emit a successful connection confirmation back to the browser:

```python
 emit('connected', {'user_id': user_id})
```

#### handle_disconnect()

The disconnect handler is essentially the connect handler in reverse. I verify the user exists in session, I call the built in flask-socketio leave_room() method on the user_id that the room is named after, and I removed the user_id from the list of online users. Finally, I broadcast that the user is offline.

```python
@socketio.on('disconnect')
def handle_disconnect():
    if 'user_id' in session:
        user_id = session['user_id']
        
        leave_room(str(user_id))
        online_users.discard(user_id)
        
        print(f'User {user_id} disconnected')
        
        emit('user_offline', {'user_id': user_id}, broadcast=True)
```

#### handle_send_message()

Handle_send_message() is the most complex handler in the project. It begins with the same pattern as the previous two handlers, verifying that the requesting user id exists in session before allowing logic to continue. Following authentication, I include a try except block that validates the provided message dictionary against the pydantic SendMessage model; if the message format doesn't match the model, I emit a validation error.

```python
class SendMessage(BaseModel):
    to: str = Field(min_length=3)
    text: str = Field(min_length=1, max_length = 10000)
```

```python
try:
    message_data = SendMessage(**data)
except ValidationError as exception:
    emit('error', {'message': 'Invalid message data', 'details': exception.errors()})
    return
```

Next, I define both sender and recipient by querying the database for both the sender ID and the recipient ID. I then verify that the recipient exists, and that the user isn't messaging themselves. In both cases, I emit errors to the sender's room and end the function early.

```python
sender = db.session.get(User, sender_id)
recipient = User.query.filter_by(username=message_data.to).first()

if not recipient:
    emit('error', {'message': 'Recipient not found'})
    return

if recipient.id == sender_id:
    emit('error', {'message': 'Cannot send message to yourself'})
    return
```

Then, I construct a message object using the SQLAlchemy Message model:

```python
class Message(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    sender_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    recipient_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    text = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
```

```python
 new_message = Message(
        sender_id=sender_id,
        recipient_id=recipient.id,
        text=message_data.text,
        timestamp=datetime.utcnow()
    )
```

I then stage the message object to be saved to the database, and save it to the database. On any error, the database change will be rolled back, an error will be emitted to the sender room, and the handler function will end early.

```
 try:
    db.session.add(new_message)
    db.session.commit()
except Exception as exception:
    db.session.rollback()
    print(f'Database error: {exception}')
    emit('error', {'message': 'Failed to save message'})
    return
```

I then build the message payload from the newly created created message object, and emit it to the target room, as well as back to the sender room for confirmation.

```python
    emit('new_message', message_payload, room=str(recipient.id))
    
    emit('message_sent', message_payload)
```

## Major Challenges

The most difficult challenge in this project revolved around unit testing web socket functionality and state management. I recently noticed that the amount of tests pytest was running did not match the number of tests found in the test files. This was due to a naming error, as pytest only captures files that begin with "test". After renaming "socket_tests.py" to "test_sockets.py", pytest successfully grabbed the socket tests, but I found they all failed except for the initial test. I verified a few tests manually and manually tested the hosted application; I knew it was functioning as expected, so I began to suspect an issue, either with state shared between tests, or a nuance of the testing library that I'd missed.

I debugged this for a few hours but was not making any progress; I'd attempted modifying my fixtures to ensure state was cleaned up before the next test, I attempted initalizing a new socket instance for every test, as well as removing the shared "online users" object that I suspected could be the cause of errors. None of these changes resolved the problem, but I'd noticed a pattern at this point, the first test always passed, and all subsequent tests failed except for the disconnection test. On a hunch, I began individually running tests, and found that they passed without issue. As a temporary workaround, I wrote a short powershell script that individually runs all tests to verify functionality.

I suspect the SocketIO server instance retains internal state between tests. My theory is that when the first test connects, the SocketIO server creates a room for that user based on their user ID. When subsequent tests attempt to connect with the same user ID, the connection succeeds but the server still has stale state from the previous connection. This explains why .is_connected() returns true but .get_received() returns empty arrays, the connection works but events aren't being captured. Tests that only verify connection state and don't check emissions pass because they don't need to capture output. Running tests individually works because each pytest process gets a fresh SocketIO server with clean room state.

## Example Runs

I documented running this project in two ways. First, an example run of using the app's full registration, authentication, and messaging capabilities can be found here: https://youtu.be/apCvHsXg3Vw. Secondly, I built a suite of unit tests who's outputs can be found in the following section. The API can be tested manually by running the front end locally, accessing the hosted version of the application, or by accessing the API directly when running locally with an application like postman or insomnia.

## Testing

### REST API Tests: [test_results.txt](test_results.txt)

Run tests in venv from root directory:

```powershell
pytest tests/test_auth.py tests/test_messages.py tests/test_users.py -v
```

* Authentication (13 tests): Registration, login, logout, session management, input validation
* Messages (16 tests): Inbox retrieval, conversation history, message filtering
* Users (7 tests): User listing, access control

### WebSocket Tests: [socket_test_results.txt](socket_test_results.txt)

Run tests in venv from root directory in powershell:

```powershell
$tests = @(
    "tests/test_sockets.py::TestSocketConnect::test_authenticated_connect_success",
    "tests/test_sockets.py::TestSocketConnect::test_connect_emits_connected",
    "tests/test_sockets.py::TestSocketConnect::test_connect_broadcasts_user_online",
    "tests/test_sockets.py::TestSocketConnect::test_unauthenticated_connect_fails",
    "tests/test_sockets.py::TestSocketDisconnect::test_disconnect_emits_user_offline",
    "tests/test_sockets.py::TestSocketDisconnect::test_disconnect_removes_from_online_users",
    "tests/test_sockets.py::TestSocketSendMessage::test_send_message_success",
    "tests/test_sockets.py::TestSocketSendMessage::test_send_message_saves_to_database",
    "tests/test_sockets.py::TestSocketSendMessage::test_send_message_correct_payload",
    "tests/test_sockets.py::TestSocketSendMessage::test_send_message_to_recipient_room",
    "tests/test_sockets.py::TestSocketSendMessage::test_send_message_without_auth_fails",
    "tests/test_sockets.py::TestSocketSendMessage::test_send_message_invalid_data",
    "tests/test_sockets.py::TestSocketSendMessage::test_send_message_text_too_short",
    "tests/test_sockets.py::TestSocketSendMessage::test_send_message_to_nonexistent_user",
    "tests/test_sockets.py::TestSocketSendMessage::test_send_message_to_self_fails",
    "tests/test_sockets.py::TestSocketSendMessage::test_send_message_username_too_short"
); foreach ($test in $tests) { Write-Host ("=" * 80); pytest $test -v }
```

* Connection (4 tests): Authentication, event emission, broadcasts
* Disconnection (2 tests): Cleanup, state management
* Real-time Messaging (10 tests): Send, validation, error handling, room delivery

## Missing Features / What's Next

### Core Functionality

I have a few plans for further development of this application both in terms of core functionality, security, and bug fixing. While functional, user discovery is not an optimal experience. All users are public, and the left hand panel must be searched through to find a user to chat with if the chat doesn't already exist. I expect to solve this by getting rid of the left panel, and adding a search bar with a results dropdown to top of the application. This would only require a small change on the front end, and new route on the backend that returns users based on the criteria provided in the search field.

In a similar vein, the application currently allows direct messaging between any users. I'd like to add an additional many to many relationship between users that elect to add other users as friends. This connection between users would allow control of messaging permissions, for example, I would not be able to send a message to a user that I'm not friends with. Similarly, this new relationship could be leveraged to build group chat functionality.

Finally, I plan to implement multimedia messaging to allow images and videos. This could be done by privately hosting the media on a web service like cloudinary, and storing the links to that media in the database. From there, I would simply have to embed the hosted media into the frontend's messaging UI.

### Security

I have three major security features that I plan to implement. The first being proper logging of registration, authentication, and websocket activity. This would allow me to apply security policies. For example, if a user has logged in unsuccessfully 3 times in a row, I could lock that account for a set period of time, lowering the probability of brute force or dictionary attacks on user accounts.

I'd also like to introduce rate limiting to the API, this would help me prevent DDOS attacks, spam account creation, brute force attacks,  resource hogging queries, and web crawler access across the app.

Finally, I'd like to add user email to the registration process, and introduce email based two factor authentication. I'd generate a key on the server side, and send the key to the given email, at which point the application could verify the key the user retrieves against what it generated. While my initial idea of implementation via gmail smtp would not work at a production scale, and introduces security risks by giving me (the gmail account owner) access to 2fa codes, I believe it's sufficient for the scale of the project.

## Final Reflection

I was initially worried that this course wouldn't be engaging due to my previous experience programming, but I'm glad I remained enrolled because I ended up finding CS5001 valuable. Working through the course material forced me to slow down, break problems into smaller pieces, and approach solutions methodically instead of relying on intuition. It also forced me to interrogate why I made the design and logical decisions I did while programming, as before I would base my work off of intuition and iterate based on the error state. While I do think this workflow has merit, this practice has made me a much better programmer, saved me time, and has provided the language and skills needed to explain the why of my work, rather than just the how.

I came into this class confident in what I can do, and while I still feel that way, I've run into a bit of a Dunning Kruger reset after seeing how much I didn't actually know. This was a scary realization at first, but after sitting with it for some time it's exciting to see how much more there is for me to learn and do. This is a stark contrast to what I'm used to feeling when I was taking certs for my IT career, which revolved around material I found dull but had financial incentive. I'm excited to move forward into this program and eventually the workforce, and am confident that I've built a strong foundation for my next steps.