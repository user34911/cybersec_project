# Cybersec course project

## Installation Insturctions
In addition to dependencies used on the course you will need django-axes
```
pip install django-axes
```
or just
```
pip install -r requirements.txt
```
Copy the project into desired folder
```
git clone git@github.com:user34911/cybersec_project.git
```
Switch to the cloned folder and run
```
python .\manage.py makemigrations
```
```
python .\manage.py migrate
```
```
python .\manage.py runserver
```
## General
This project uses the 2021 [owasp list](https://top10.owasp.org/2021/A07_2021-Identification_and_Authentication_Failures/)

## Flaw 1 A01 Broken Access Control
This flaw can be seen in two places. Firstly the flaw allowing access to profile pages can be found on [Line 82](https://github.com/user34911/cybersec_project/blob/a57a7cedec7ae062aac77072ec24cb63d1befac7/lsecure/views.py#L82) in `views.py`. The same flaw is also present on [Line 162](https://github.com/user34911/cybersec_project/blob/a57a7cedec7ae062aac77072ec24cb63d1befac7/lsecure/views.py#L162) of the same file

### Description on flaw
In the insecure implementation the server doesn't check who is trying to access the profile information or history. As a result of this anyone can see everyone's profile and history including their recovery pin. For example when logged in as user *Alice* we can see our own profile and history.

![flaw-1-before-1](./screenshots/flaw-1-before-1.png)
![flaw-1-before-3](./screenshots/flaw-1-before-3.png)

But in addition to our own information we can also see other user's information. For example an user named *Bob* has an user_id of 2, and just by changing the urls 1 to 2 we can see their profile and history.

![flaw-1-before-2](./screenshots/flaw-1-before-2.png)
![flaw-1-before-4](./screenshots/flaw-1-before-4.png)

### How to fix
Fixing the flaw is fairly simple. We just need the server to check if the one requesting the page should have access to the page. We can do this by checking if the requesting user's id matches the id of the requested user's information. In practice we can just add two lines of code to fix the issue:
```
if request.user.id != user_id:
    return HttpResponse("Forbidden", status=403)
```
After applying the fix we can again try logged in as *Alice* to access the same pages

![flaw-1-after-1](./screenshots/flaw-1-after-1.png)
![flaw-1-after-3](./screenshots/flaw-1-after-3.png)
![flaw-1-after-2](./screenshots/flaw-1-after-2.png)
![flaw-1-after-4](./screenshots/flaw-1-after-4.png)

This time we can see that the server doesn't let us access *Bob*'s profile or history instead giving us *forbidden*.

## Flaw 2 A02 Cryptographic Failures
This flaw is located on [line 42](https://github.com/user34911/cybersec_project/blob/a57a7cedec7ae062aac77072ec24cb63d1befac7/lsecure/views.py#L42) and [line 211](https://github.com/user34911/cybersec_project/blob/3adc310f1b534ef55b47f442556432d175c2f55c/lsecure/views.py#L211) in `views.py`.

### Description on flaw
This app features recovery PIN's for every account, however these recovery PINs are not encrypted in any way and are stored as are. This obviously is not very secure and by for example accessing the User database we can currently see the security PIN of every account. For example by accessing the shell and looking at profile objects we can see every user's recovery pin

![flaw-2-before-1](./screenshots/flaw-2-before-1.png)

### How to fix
This flaw can be fixed by hashing the recovery PINs. In practice this can be simply done by using djangos password hasher `make_password` and adding a line of code
```
profile.recovery_pin = make_password(pin)
```
And then when recovering password check if PINs match by adding
```
if check_password(pin, profile.recovery_pin):
...
```
Now after the fix we can make a new account named *jacob* with a recovery PIN *6767*

![flaw-2-after-1](./screenshots/flaw-2-after-1.png)

And when we go to look at all the users in shell again we can see that the there is a new user with user_id 6, and their recovery PIN is not readable.

![flaw-2-after-2](./screenshots/flaw-2-after-2.png)

## Flaw 3 A03 Injection
This flaw is present on [line 173](https://github.com/user34911/cybersec_project/blob/a57a7cedec7ae062aac77072ec24cb63d1befac7/lsecure/views.py#L173)  in `views.py`.

### Flaw description
Any user can inject SQL commands into the search bar which then get executed as part of the command. This leaves the database vulnerable which of course isn't desireable. For example if we type in to the search `' OR 1=1 --` we can get all the users.

![flaw-3-before-1](./screenshots/flaw-3-before-1.png)

### How to fix
To fix this flaw we insert user input straight into the SQL command, but instead we parametrizise it. This makes it so the input will never be treated as an executable command. In practice this means changing the `cursor.execute` to
```
cursor.execute(
    """
    SELECT id, username
    FROM auth_user
    WHERE username LIKE %s
    """, 
    [f"%{q}%"])
```
Now after the fix if we try searching the same keyword our search gives us nothing

![flaw-3-after-1](./screenshots/flaw-3-after-1.png)

## Flaw 4 A09 Security Logging and Monitoring Failures
This flaw is present on [line 66](https://github.com/user34911/cybersec_project/blob/a57a7cedec7ae062aac77072ec24cb63d1befac7/lsecure/views.py#L66) in `views.py`.

### Flaw description
There is no way for the server admin to know if someone has failed a login attempt. This means that someone could attack the server by repeatedly guessing passwords and no one would be any the wiser. The attack could easily drown in all the other GET/POST requests. When looking at the console and tring to login with incorrect credentials all we see is a POST

![flaw-4-before-1](./screenshots/flaw-4-before-1.png)

### How to fix
This flaw is relatively easy to fix, we just need to add a logger that notifies us when a login is failed, and in this case also tells us the username of the account that failed the login. This can be done by simply adding this line after the login if statement
```
logger.warning(f"Failed login {username}")
```
Now when trying to login with incorrect credentials we get a message in the console

![flaw-4-after-1](./screenshots/flaw-4-after-1.png)

## Flaw 5 A07 Identification and Authentication Failures 
This flaw is present in the `settings.py`. in the form of missing imports on lines [42](https://github.com/user34911/cybersec_project/blob/a57a7cedec7ae062aac77072ec24cb63d1befac7/cybersec_project/settings.py#L42) and [54](https://github.com/user34911/cybersec_project/blob/a57a7cedec7ae062aac77072ec24cb63d1befac7/cybersec_project/settings.py#L54). Then also in the same file from [line 136](https://github.com/user34911/cybersec_project/blob/a57a7cedec7ae062aac77072ec24cb63d1befac7/cybersec_project/settings.py#L136) onwards.

### Flaw description
The server currently, even with logging enabled, allows automated attacks like brute forcing without doing anything to them. To demonstrate this we will keep the logging from the previous flaw on and try to repeatedly login to *bob*'s acocunt with incorrect credentials.

![flaw-5-before-1](./screenshots/flaw-5-before-1.png)

As can be seen we can attempt to login 7 consecutive times to *bob*'s account with no problems.

### How to fix
This flaw can be fixed by enabling axing. This means that the server will lock the account that get's attacked after in our case 5 times for 1 hour. In practice this means simply adding a library that handles the axing in our stead and configuring it. In this case Django axes was used, and enabling it just required one to add them to installed apps and middleware
```
INSTALLED_APPS = [
    ...
    'axes',

MIDDLEWARE = [
    ...
    'axes.middleware.AxesMiddleware',
]

```
And then configuring
```
AUTHENTICATION_BACKENDS = [
    #'axes.backends.AxesStandaloneBackend',
    #'django.contrib.auth.backends.ModelBackend',
]

AXES_FAILURE_LIMIT = 5
AXES_COOLOFF_TIME = 1
AXES_LOCKOUT_PARAMETERS = ["username"]
```

After axing has been enabled we can once again try to login to this time *john*'s account concecutively with the wrong credentials.

![flaw-5-after-1](./screenshots/flaw-5-after-1.png)
![flaw-5-after-2](./screenshots/flaw-5-after-2.png)

Now after the fix we can see that every failed login attemt firstly gets recorded and when the maximum allowed number of tries gets exceeded that user get's locked, and the browser display an error message. In our case the limit is 5 tries and after that the user gets locked for 1 hour.
