from django.contrib import admin
from .models import User, Node, Edge

admin.site.register(Node)
admin.site.register(Edge)