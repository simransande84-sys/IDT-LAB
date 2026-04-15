import os
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from planner.models import Profile, Glass, Hardware, RuleEngine, WindowDesign

class Command(BaseCommand):
    help = 'Seeds the database with sample profiles, hardware, glass, and rules.'

    def handle(self, *args, **kwargs):
        # Create superuser
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
            self.stdout.write(self.style.SUCCESS('Created superuser: admin / admin123'))
            
        # Create Glass
        g1, _ = Glass.objects.get_or_create(type='6mm Clear Tempered', thickness=6.0, defaults={'cost_per_sqm': 45.00})
        g2, _ = Glass.objects.get_or_create(type='5mm Frosted', thickness=5.0, defaults={'cost_per_sqm': 35.00})
        
        # Create Profiles
        p1, _ = Profile.objects.get_or_create(name='Standard Outer Frame 45mm', type='frame', defaults={
            'cost_per_meter': 8.50, 'cutting_rule_deduction': 0
        })
        p2, _ = Profile.objects.get_or_create(name='Heavy Sliding Sash', type='sash', defaults={
            'cost_per_meter': 6.20, 'cutting_rule_deduction': 35.0
        })
        p3, _ = Profile.objects.get_or_create(name='Euro-Groove Casement Sash', type='sash', defaults={
            'cost_per_meter': 7.10, 'cutting_rule_deduction': 42.0
        })
        p4, _ = Profile.objects.get_or_create(name='3-Way Bottom Track', type='track', defaults={
            'cost_per_meter': 9.00, 'cutting_rule_deduction': 0
        })
        
        # Create Hardware
        h1, _ = Hardware.objects.get_or_create(name='Pop-up Central Lock', type='Handle', defaults={'cost_per_unit': 12.00})
        h2, _ = Hardware.objects.get_or_create(name='Nylon Heavy Duty Roller', type='Roller', defaults={'cost_per_unit': 4.50})
        h3, _ = Hardware.objects.get_or_create(name='SS Friction Stay 16"', type='Hinge', defaults={'cost_per_unit': 18.00})
        
        # Create Rules
        r1, created = RuleEngine.objects.get_or_create(typology='sliding')
        if created:
            r1.required_profiles.add(p1, p2, p4)
            r1.required_hardware.add(h1, h2)
            
        r2, created = RuleEngine.objects.get_or_create(typology='casement')
        if created:
            r2.required_profiles.add(p1, p3)
            r2.required_hardware.add(h1, h3)

        self.stdout.write(self.style.SUCCESS('Successfully seeded core sample data and test rules!'))
