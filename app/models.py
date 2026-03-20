from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    ROLE_CHOICES = (
        ('PASSENGER', 'Passenger'),
        ('DRIVER', 'Driver'),
    )
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    

class Node(models.Model):
    name = models.CharField(max_length=100, unique=True)
    def __str__(self):
        return self.name
    
class Edge(models.Model):
    from_node = models.ForeignKey(Node, related_name='outgoing_edges', on_delete=models.CASCADE)
    to_node = models.ForeignKey(Node, related_name='incoming_edges', on_delete=models.CASCADE)

    class Meta: 
        unique_together = ('from_node', 'to_node')

    def __str__(self):
        return f"{self.from_node} -> {self.to_node}"
    


class Trip(models.Model):
    driver = models.ForeignKey('User', on_delete=models.CASCADE)
    start_node = models.ForeignKey(Node, related_name='trips_starts', on_delete=models.CASCADE)
    end_node = models.ForeignKey(Node, related_name='trips_ends', on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    route = models.JSONField(default=list)  

    STATUS_CHOICES = (
        ('PLANNED', 'Planned'),
        ('ACTIVE', 'Active'),
        ('COMPLETED', 'Completed'),
        ('CANCELLED', 'Cancelled'),
    )
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PLANNED')

    max_passengers = models.IntegerField()

    current_node = models.ForeignKey(
        'Node',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='current_trips'
    )
    def __str__(self):
        return f"Trip from {self.start_node} to {self.end_node} by {self.driver.username}"
    
    def accepted_offers(self):
        return self.offers.filter(is_accepted=True)
    
    
class CarpoolRequest(models.Model):
    passenger = models.ForeignKey('User', on_delete=models.CASCADE)

    pickup_node = models.ForeignKey(
        'Node',
        on_delete=models.CASCADE,
        related_name='pickup_requests'
    )
    drop_node = models.ForeignKey(
        'Node',
        on_delete=models.CASCADE,
        related_name='drop_requests'
    )

    status = models.CharField(
        max_length=20,
        choices=[
            ('OPEN', 'Open'),
            ('CONFIRMED', 'Confirmed'),
            ('CANCELLED', 'Cancelled'),
        ],
        default='OPEN'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.passenger} | {self.pickup_node} → {self.drop_node}"
        
class Offer(models.Model):
    trip = models.ForeignKey('Trip', on_delete=models.CASCADE, related_name='offers')
    request = models.ForeignKey('CarpoolRequest', on_delete=models.CASCADE, related_name='offers')

    detour = models.IntegerField()
    fare = models.FloatField()


    status = models.CharField(
        max_length=20,
        choices=[
            ('PENDING', 'Pending'),
            ('ACCEPTED', 'Accepted'),
            ('REJECTED', 'Rejected'),
        ],
        default='PENDING'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Offer for {self.request} on {self.trip} | Detour: {self.detour} mins | Fare: ${self.fare}"
    

class Carpool(models.Model):
    trip = models.ForeignKey('Trip', on_delete=models.CASCADE, related_name='carpools')
    request = models.ForeignKey('CarpoolRequest', on_delete=models.CASCADE, related_name='carpools')
    passenger = models.ForeignKey('User', on_delete=models.CASCADE)

    pickup_node = models.ForeignKey(
        'Node',
        on_delete=models.CASCADE,
        related_name='carpool_pickups'
    )
    drop_node = models.ForeignKey(
        'Node',
        on_delete=models.CASCADE,
        related_name='carpool_drops'
    )

    fare = models.FloatField()
    
    status = models.CharField(
        max_length=20,
        choices=[
            ('ACTIVE', 'Active'),
            ('CONFIRMED', 'Confirmed'),
            ('COMPLETED', 'Completed'),
            ('CANCELLED', 'Cancelled'),
        ],
        default='ACTIVE'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Carpool for {self.request} on {self.trip}"
