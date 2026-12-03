### Installation Insturctions

### General
Using the 2021 list

## Flaw 1 Broken access control
[Line 87 in `views.py`](https://github.com/user34911/cybersec_project/blob/e758adaef32626dbcfb7dd4aa3d6565a8c4a4117/lsecure/views.py#L87) 

### Description on flaw
In the insecure implementation the server doesn't check who is trying to access the profile information or history. As a result of this anyone can see everyone's profile and history including their recovery pin. For example when logged in as user *Alice* we can see our own profile and history.

![flaw-1-before-1](./cybersec_project/screenshots/flaw-1-before-1.png)
![flaw-1-before-3](./cybersec_project/screenshots/flaw-1-before-3.png)

But in addition to our own information we can also see other user's information. For example an user named *Bob* has an user_id of 2, and just by changing the urls 1 to 2 we can see their profile and history.

![flaw-1-before-2](./cybersec_project/screenshots/flaw-1-before-2.png)
![flaw-1-before-4](./cybersec_project/screenshots/flaw-1-before-4.png)

### How to fix
Fixing the flaw is fairly simple. We just need the server to check if the one requesting the page should have access to the page. We can do this by checking if the requesting user's id matches the id of the requested user's information. In practice we can just add two lines of code to fix the issue:
```
if request.user.id != user_id:
    return HttpResponse("Forbidden", status=403)
```
After applying the fix we can again try logged in as *Alice* to access the same pages

![flaw-1-before-1](./cybersec_project/screenshots/flaw-1-after-1.png)
![flaw-1-before-3](./cybersec_project/screenshots/flaw-1-after-3.png)
![flaw-1-before-2](./cybersec_project/screenshots/flaw-1-after-2.png)
![flaw-1-before-4](./cybersec_project/screenshots/flaw-1-after-4.png)

This time we can see that the server doesn't let us access *Bob*'s profile or history instead giving us *forbidden*.

## Flaw 3 Injection