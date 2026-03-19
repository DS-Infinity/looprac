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
    from_node = models.ForeignKey(Node, related_name='from_edges', on_delete=models.CASCADE)
    to_node = models.ForeignKey(Node, related_name='to_edges', on_delete=models.CASCADE)

    class Meta: 
        unique_together = ('from_node', 'to_node')

    def __str__(self):
        return f"{self.from_node} -> {self.to_node}"

