from django.http import HttpResponse
from django.shortcuts import render, redirect
from django.contrib.auth import get_user_model, authenticate, login, logout
from django.contrib.auth.decorators import login_required

from app.models import CarpoolRequest, Node, Trip

from .utils import shortest_path, nearby_requests, find_optimal_route, build_full_path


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
        trips = Trip.objects.filter(driver=request.user)
        nearby = []
        for trip in trips:
            nearby.extend(nearby_requests(trip.route, request.user))
        # print(nearby)          
        return render(request, 'driver_dashboard.html', {'trips': trips, 'nearby': nearby})
  
    else:
        confirmed_carpools = CarpoolRequest.objects.filter(passenger=request.user, status='CONFIRMED')
        sent_requests = CarpoolRequest.objects.filter(passenger=request.user, status='OPEN')
        pending_offers = CarpoolRequest.objects.filter(offers__request__passenger=request.user, offers__status='PENDING').distinct()
        return render(request, 'passenger_dashboard.html', {
            'confirmed_carpools': confirmed_carpools,
            'sent_requests': sent_requests,
            'pending_offers': pending_offers
        })

    
@login_required
def logout_view(request):
    logout(request)
    return redirect('/')

def create_trip(request):
    if request.method == "POST":
        from_node_name = request.POST["from_node"]
        to_node_name = request.POST["to_node"]
        max_passengers = int(request.POST["max_passengers"])

        from_node = Node.objects.get(name=from_node_name)
        to_node = Node.objects.get(name=to_node_name)

        route = shortest_path(from_node, to_node)
        json_route = [node.id for node in route] if route else []

        trip = Trip.objects.create(
            driver=request.user,
            start_node=from_node,
            end_node=to_node,
            max_passengers=max_passengers,
            route=json_route
        )
        return redirect('dashboard')
    else:
        nodes = Node.objects.all()
        return render(request, 'create_trip.html', {'nodes': nodes})
    
@login_required
def create_request(request):
    if request.user.role != 'PASSENGER':
        return HttpResponse("Only passengers can create requests.", status=403)
    if request.method == "POST":
        pickup_node_name = request.POST["pickup_node"]
        drop_node_name = request.POST["drop_node"]

        pickup_node = Node.objects.get(name=pickup_node_name)
        drop_node = Node.objects.get(name=drop_node_name)

        CarpoolRequest.objects.create(
            passenger=request.user,
            pickup_node=pickup_node,
            drop_node=drop_node
        )
        return redirect('dashboard')
    else:
        nodes = Node.objects.all()
        return render(request, 'create_request.html', {'nodes': nodes})
    

@login_required
def delete_trip(request, trip_id):
    try:
        trip = Trip.objects.get(id=trip_id, driver=request.user)
        trip.delete()
        return redirect('dashboard')
    except Trip.DoesNotExist:
        return HttpResponse("Trip not found or you don't have permission to delete it.", status=404)