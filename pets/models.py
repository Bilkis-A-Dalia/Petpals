from django.db import models
from django.contrib.auth.models import User

CATEGORY_CHOICES = [
    ('Dog', 'Dog'),
    ('Cat', 'Cat'),
    ('Bird', 'Bird'),
    ('Other', 'Other'),
]

category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='Other')

class Pet(models.Model):
    name = models.CharField(max_length=100)
    pet_type = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    age = models.PositiveIntegerField()
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to='pets/', default='default_pet.jpg')
    posted_by = models.ForeignKey(User, on_delete=models.CASCADE)
    available = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.pet_type})"
