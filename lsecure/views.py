import random
import logging

from django.shortcuts import (
    render,
    redirect
)

from django.contrib.auth.models import User
from django.contrib.auth import (
    login,
    logout,
    authenticate
)

from django.http import HttpResponse
from django.db import connection

from .models import (
    Profile,
    GambleHistory
)

# A02 fix:
# from django.contrib.auth.hashers import make_password, check_password

logger = logging.getLogger(__name__)


def home(request):
    return render(request, "home.html")


def register(request):
    if request.method == "POST":
        username = request.POST["username"]
        password = request.POST["password"]
        pin = request.POST["pin"]

        user = User.objects.create_user(username=username, password=password)
        profile = user.profile
        profile.recovery_pin = pin

        # A02 CRYPTOGRAPHIC FAILURE FIX:
        # profile.recovery_pin = make_password(pin)

        profile.save()

        return redirect("/login/")

    return render(request, "register.html")


def recover_password(request):
    error = None
    success = None
    if request.method == "POST":
        username = request.POST.get("username")
        pin = request.POST.get("pin")
        new_password = request.POST.get("new_password")

        try:
            user = User.objects.get(username=username)
            profile = user.profile

            if profile.recovery_pin == pin:
            # A02 FIX: (comment out if statement above)
            # if check_password(pin, profile.recovery_pin):
                user.set_password(new_password)
                user.save()
                success = "Password changed successfully!"

            else:
                error = "Incorrect recovery PIN"

        except User.DoesNotExist:
            error = "User does not exist"

    return render(
        request,
        "recover.html",
        {
            "error": error,
            "success": success
        }
    )


def insecure_login(request):
    if request.method == "POST":
        username = request.POST["username"]
        password = request.POST["password"]

        try:
            user = authenticate(request, username=username, password=password)
            if user:
                login(request, user)
                return redirect("/")

            # A09 NO LOGGING FIX:
            # logger.warning(f"Failed login {username}")

        except:
            pass

    return render(request, "login.html")


def logout_view(request):
    logout(request)
    return redirect("/")


def profile(request, user_id):
    user = User.objects.get(id=user_id)

    # A01 BROKEN ACCESS CONTROL FIX:
    # if request.user.id != user_id:
        # return HttpResponse("Forbidden", status=403)

    return render(request, "profile.html", {"profile_user": user})


def gamble(request):
    if not request.user.is_authenticated:
        return redirect("/login/")

    profile = request.user.profile
    result_data = None
    last_bet = request.session.get("last_bet", 10)

    if request.method == "POST":
        try:
            bet = int(request.POST["bet"])

            if bet <= 0:
                return HttpResponse("Invalid bet")

            if profile.credits < bet:
                return HttpResponse("Not enough credits")

            request.session["last_bet"] = bet

            player_roll = (random.randint(1, 6) + random.randint(1, 6))
            computer_roll = (random.randint(1, 6) + random.randint(1, 6))

            if player_roll > computer_roll:
                profile.credits += bet
                result = "WIN"

            elif player_roll < computer_roll:
                profile.credits -= bet
                result = "LOSE"

            else:
                result = "TIE"

            profile.save()

            GambleHistory.objects.create(
                user=request.user,
                bet_amount=bet,
                player_roll=player_roll,
                computer_roll=computer_roll,
                result=result
            )

            result_data = {
                "bet": bet,
                "player_roll": player_roll,
                "computer_roll": computer_roll,
                "result": result,
                "credits": profile.credits,
            }

        except Exception as e:
            result_data = {"error": str(e)}

    return render(
        request,
        "gamble.html",
        {
            "credits": profile.credits,
            "result_data": result_data,
            "last_bet": last_bet,
        }
    )


def history(request, user_id):
    records = (
        GambleHistory.objects
        .filter(user_id=user_id)
        .order_by("-created")
    )

    # A01 BROKEN ACCESS CONTROL FIX:
    # if request.user.id != user_id:
        # return HttpResponse("Forbidden", status=403)

    return render(request, "history.html", {"records": records})


def search_users(request):
    q = request.GET.get("q", "")
    users = []

    if q:
        sql = f"""
        SELECT id, username
        FROM auth_user
        WHERE username LIKE '%{q}%'
        """

        with connection.cursor() as cursor:
            cursor.execute(sql)

            # A03 SQL INJECTION FIX:
            # cursor.execute(
            # """
            # SELECT id, username
            # FROM auth_user
            # WHERE username LIKE %s
            # """,
            # [f"%{q}%"])

            users = cursor.fetchall()

    return render(request, "search.html", {"users": users})