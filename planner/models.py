from django.db import models
from django.contrib.auth.models import User

TYPOLOGY_CHOICES = [
    ('sliding', 'Sliding'),
    ('casement', 'Casement'),
    ('fixed', 'Fixed'),
]

FINISH_CHOICES = [
    ('anodized', 'Anodized'),
    ('powder_coated', 'Powder Coated'),
    ('wood_finish', 'Wood Finish'),
]

PROFILE_TYPE_CHOICES = [
    ('frame', 'Frame'),
    ('sash', 'Sash'),
    ('mullion', 'Mullion'),
    ('beading', 'Beading'),
    ('track', 'Track'),
]

class Profile(models.Model):
    """
    Represents an aluminum or uPVC profile (e.g., Frame, Sash)
    used to build windows and doors.
    """
    name = models.CharField(max_length=100)
    type = models.CharField(max_length=50, choices=PROFILE_TYPE_CHOICES)
    cost_per_meter = models.DecimalField(max_digits=10, decimal_places=2)
    cutting_rule_deduction = models.FloatField(help_text="Deduction rule in mm")

    def __str__(self):
        return f"{self.name} ({self.get_type_display()})"


class Glass(models.Model):
    """
    Represents glass types used in fabrication.
    """
    type = models.CharField(max_length=100)
    thickness = models.FloatField(help_text="Thickness in mm")
    cost_per_sqm = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.type} - {self.thickness}mm"


class Hardware(models.Model):
    """
    Represents hardware components like handles, rollers, hinges.
    """
    name = models.CharField(max_length=100)
    type = models.CharField(max_length=50, help_text="e.g., Handle, Roller, Hinge")
    cost_per_unit = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return self.name


class WindowDesign(models.Model):
    """
    Stores user inputs for a specific window/door design request.
    It will be used to generate material calculations and quotation.
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='designs')
    code = models.CharField(max_length=50, unique=True, help_text="Unique identifier for the window")
    width = models.FloatField(help_text="Width in mm")
    height = models.FloatField(help_text="Height in mm")
    typology = models.CharField(max_length=50, choices=TYPOLOGY_CHOICES)
    mesh_option = models.BooleanField(default=False)
    glass_type = models.ForeignKey(Glass, on_delete=models.SET_NULL, null=True, blank=True)
    finish_selection = models.CharField(max_length=50, choices=FINISH_CHOICES)
    quantity = models.IntegerField(default=1)
    
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.code} - {self.get_typology_display()} ({self.width}x{self.height})"


class RuleEngine(models.Model):
    """
    Defines business rules: Links a specific typology (e.g., sliding window)
    to the profiles and hardware required.
    """
    typology = models.CharField(max_length=50, choices=TYPOLOGY_CHOICES, unique=True)
    required_profiles = models.ManyToManyField(Profile, related_name="rules")
    required_hardware = models.ManyToManyField(Hardware, related_name="rules")

    def __str__(self):
        return f"Rules for {self.get_typology_display()}"
