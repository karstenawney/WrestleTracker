import pickle
from datetime import datetime
from pathlib import Path
import random
import hashlib

FILENAME = "save.pkl"

# Wrestling tournament tracker

# Features: 

# Dictionary of Wrestlers.   {wrestler_id: (name, team, weight, last_updated)}
# Dictionary of Tournaments. {tournament_id: (name, location, date, start_time, [wrestler_id], [(wrestler_A, wrestler_B, scoreA, scoreB, completed)])}

# Users.                     {username: (SHA256(password), salt, account_type, team=None)}

# sessions.                  {username: (SID, expiry)}

# Account types: Developer, Admin, Tournament_Manager, Coach, Score_Clock
# Teams: for example for a wrestling team ABA, all their wrestlers would be group = "ABA", and a coach who's account's team is "ABA" could access and change their weight, but another team's coach could not. 

def init():
    wrestlers = {}
    tournaments = {}
    users = {}
    sessions = {}
    return wrestlers, tournaments, users, sessions


def save_to_file():
    with open(FILENAME, 'wb') as f:
        pickle.dump((wrestlers, tournaments, users, sessions), f)

def load_from_file():
    global wrestlers, tournaments, users, sessions
    try:
        with open(FILENAME, 'rb') as f:
            wrestlers, tournaments, users, sessions = pickle.load(f)
    except Exception as e:
        print (f"Attempted to load a corrupted save file... {e}")
        path = Path(FILENAME)
        path.rename(path.with_stem(f"corrupted_save_{datetime.now().strftime("%Y-%m-%d %H:%M:%S")}_{random.randint(0, 999)}.pkl"))
        exit()

def check_session(username, sid):
    if username in sessions:
        session_id, expiry = sessions[username]
        if session_id == sid and expiry > datetime.now():
            return True
        else:
            del sessions[username]
    return False

def auth_user(username, password):
    if username in users:
        passhash, salt, account_type, team = users[username]
        psw = password + salt
        passhash2 = hashlib.sha256(psw.encode("utf-8")).hexdigest()
        if passhash == passhash2:
            sessions[username] = (random.randint(100000, 999999), datetime.now())
            return True
    return False

def add_wrestler(name, team, weight, requester_username, sid):
    if check_session(requester_username, sid):
        if users[requester_username][2] in ["Developer", "Admin", "Tournament_Manager"] or users[requester_username][3] == team:
            # Add the wrestler
            wrestlers[name] = (name, team, weight, datetime.now())
            return True
    return False

def add_user(username, password, account_type, team=None):
    if username not in users:
        salt = str(random.randint(100000, 999999))
        psw = password + salt
        passhash = hashlib.sha256(psw.encode("utf-8")).hexdigest()
        users[username] = (passhash, salt, account_type, team)
        return True
    return False


def create_tournament(name, location, date, start_time, requester_username, sid):
    if check_session(requester_username, sid):
        if users[requester_username][2] in ["Developer", "Admin", "Tournament_Manager"]:
            tournament_id = len(tournaments) + 1
            tournaments[tournament_id] = (name, location, date, start_time, [], [])
            return tournament_id
    return None


if __name__ == "__main__":
    path = Path(FILENAME)
    if not path.exists():
        wrestlers, tournaments, users, sessions = init()
        save_to_file()
    else:
        load_from_file()