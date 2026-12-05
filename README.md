# Pocket Journal

## About the project

Pocket Journal is a simple web application made using Python and Django.

Users can create an account, log in, write private journal entries, edit them, delete them and search for entries.

The application intentionally contains five security flaws from the OWASP Top 10 (2021) list. The fixes are included in the code but are commented out.

## Security flaws

- Flaw 1 - A01 - Broken Access Control
- Flaw 2 - A02 - Cryptographic Failures
- Flaw 3 - A03 - Injection
- Flaw 4 - A07:2021 - Identification and Authentication Failures
- Flaw 5 - A09:2021 - Security Logging and Monitoring Failures

## Installation and running the application

Make sure Python is installed on your computer. Download the repository, open the project folder and open a terminal.

### Windows (Command Prompt)

Create and activate a virtual environment:

```cmd
python -m venv .venv
.venv\Scripts\activate.bat
```

Install the required dependencies:

```cmd
python -m pip install -r requirements.txt
```

Set a secret key for local testing:

```cmd
set DJANGO_SECRET_KEY=local-testing-key
```

Create the database and start the server:

```cmd
python manage.py migrate
python manage.py runserver
```

### Linux and Mac

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the required dependencies:

```bash
python -m pip install -r requirements.txt
```

Set a secret key for local testing:

```bash
export DJANGO_SECRET_KEY=local-testing-key
```

Create the database and start the server:

```bash
python manage.py migrate
python manage.py runserver
```

### Open the application

Open the following address in your browser:

http://127.0.0.1:8000/

Create two test accounts and add some journal entries to each account for testing.

## Important things to keep in mind while testing

- Keep the virtual environment activated while working on the project.
- The secret key needs to be set again if you open a new terminal.
- The flaws are enabled by default, and the fixes are commented out.
- I recommend testing one flaw at a time to make it easier to see the difference before and after the fix.
- When enabling a fix, make sure to comment out the original vulnerable lines if they are being replaced.
- Most of the flaws and their fixes can be found in `journal/views.py`.
- The A09 logging configuration can also be found in `pocket_journal/settings.py`.
- Save the files after making changes and make sure the Django server is running.

### A02 - Password hashing

When enabling the A02 fix, make sure to enable the hashing import and both the registration and login fixes.

Existing passwords are stored in plaintext, so they need to be converted into hashed passwords.

Stop the server using `Ctrl + C` and run:

```bash
python manage.py hash_legacy_passwords
```

Then restart the server:

```bash
python manage.py runserver
```

You should now be able to log in using your original passwords.

If you disable the A02 fix again, accounts with hashed passwords will no longer work with the original plaintext login system. You can create new test accounts for further testing.

This happens because changing the code back does not change the passwords already stored in the database.

### A07 - Login throttling

After enabling the fix, the sixth login attempt is blocked after five failed attempts. The restriction lasts for 15 minutes from the last counted failure.

Make sure all three parts of the A07 fix are enabled.

You can use another test account to check that normal login still works.

### A09 - Security logging

Make sure to enable the A09 fix in `views.py` and the `LOGGING` configuration in `settings.py`.

Failed login attempts will appear in the terminal and in a file called `security.log`, which is automatically created in the project folder.

Repeated failed login attempts are recorded as ERROR events starting from the fifth failed attempt.

## Screenshots

The `screenshots` folder contains screenshots showing the effects of all five security flaws before and after applying their fixes.
