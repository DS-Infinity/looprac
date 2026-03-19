from django.http import HttpResponse
from django.shortcuts import render, redirect
from django.contrib.auth import get_user_model, authenticate, login, logout
from django.contrib.auth.decorators import login_required


def index(request):
    return render(request, "index.html")


User = get_user_model()

def signup(request):
    if request.method == "POST":
        username = request.POST["username"]
        password = request.POST["password"]
        role = request.POST["role"]

        user = User.objects.create_user(username=username, password=password, role=role)
        return redirect("login")

    return render(request, "signup.html")


def user_login(request):
    if request.method == "POST":
        username = request.POST["username"]
        password = request.POST["password"]

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect("dashboard")
        else:
            return render(request, "login.html", {"error": "Invalid credentials"})

    return render(request, "login.html")

@login_required
def dashboard(request):
    if request.user.role == 'DRIVER':
        return render(request, 'driver_dashboard.html')
  
    else:
        return render(request, 'passenger_dashboard.html')
    
@login_required
def logout_view(request):
    logout(request)
    return redirect('/')