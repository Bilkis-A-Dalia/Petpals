from django.db import models
from django.contrib.auth.models import User

# --------------------------
# 1. Regular Pet Care Guides
# --------------------------
class Guide(models.Model):
    CATEGORY_CHOICES = [
        ('Dogs', 'Dogs'),
        ('Cats', 'Cats'),
        ('Birds', 'Birds'),
        ('General', 'General'),
        ('Others', 'Others'),
    ]

    title = models.CharField(max_length=200)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default='General')
    content = models.TextField()
    image = models.ImageField(upload_to='guides/', blank=True, null=True)
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title
