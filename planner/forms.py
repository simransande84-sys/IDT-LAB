from django import forms
from .models import WindowDesign

class WindowDesignForm(forms.ModelForm):
    class Meta:
        model = WindowDesign
        fields = [
            'code', 'width', 'height', 'typology', 
            'mesh_option', 'glass_type', 'finish_selection', 'quantity'
        ]
        # Inject standard Bootstrap 5 classes into form elements naturally
        widgets = {
            'code': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., W-01'}),
            'width': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Width in mm'}),
            'height': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Height in mm'}),
            'typology': forms.Select(attrs={'class': 'form-select'}),
            'mesh_option': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'glass_type': forms.Select(attrs={'class': 'form-select'}),
            'finish_selection': forms.Select(attrs={'class': 'form-select'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control', 'min': '1', 'value': '1'}),
        }
        labels = {
            'code': 'Window/Door Code',
            'mesh_option': 'Include Mosquito Mesh',
            'glass_type': 'Glazing Option',
            'finish_selection': 'Profile Finish',
        }
