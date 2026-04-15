from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import WindowDesign, RuleEngine
from .reports import generate_pdf_quotation, generate_excel_boq
from .optimization import optimize_cutting

@login_required
def dashboard(request):
    """
    User dashboard to view past designs.
    """
    designs = WindowDesign.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'planner/dashboard.html', {'designs': designs})

@login_required
def create_design(request):
    """
    Form view to create a new design. 
    """
    from .forms import WindowDesignForm 
    
    if request.method == 'POST':
        form = WindowDesignForm(request.POST)
        if form.is_valid():
            design = form.save(commit=False)
            design.user = request.user
            design.save()
            messages.success(request, 'Design created successfully.')
            return redirect('design_result', pk=design.pk)
    else:
        form = WindowDesignForm()
    
    return render(request, 'planner/create_design.html', {'form': form})

# ---------- BUSINESS LOGIC -----------

def calculate_materials(design):
    """
    Core business logic to calculate lengths, quantities, and cost.
    Takes a WindowDesign instance and returns a detailed dictionary of calculations.
    """
    try:
        rule = RuleEngine.objects.get(typology=design.typology)
    except RuleEngine.DoesNotExist:
        return {"error": "No rule engine configured for this typology."}
    
    # 1. Glass Calculation
    # Area in square meters (width and height are in mm)
    glass_area_sqm = (design.width * design.height) / 1_000_000
    glass_cost = 0
    if design.glass_type:
        glass_cost = float(glass_area_sqm) * float(design.glass_type.cost_per_sqm)
    
    # 2. Profiles Calculation
    # A basic window has 2 width pieces + 2 height pieces for each profile type.
    # We apply specific deductions based on the profile type mapping.
    profiles_data = []
    total_profile_cost = 0
    for profile in rule.required_profiles.all():
        cut_w = design.width - profile.cutting_rule_deduction
        cut_h = design.height - profile.cutting_rule_deduction
        
        # 2 horizontal and 2 vertical cuts per unit. We feed the gross total list to our optimizer.
        cut_lengths = [cut_w] * (2 * design.quantity) + [cut_h] * (2 * design.quantity)
        opt_plan = optimize_cutting(cut_lengths, standard_bar_length=6000)
        
        # Calculate standard theoretical cost
        total_length_mm = (cut_w * 2) + (cut_h * 2)
        total_length_m = total_length_mm / 1000
        cost = total_length_m * float(profile.cost_per_meter)
        total_profile_cost += cost
        
        profiles_data.append({
            "name": profile.name,
            "type": profile.get_type_display(),
            "cut_width": cut_w,
            "cut_height": cut_h,
            "quantity_w": 2,
            "quantity_h": 2,
            "total_length_m": round(total_length_m, 2),
            "cost": round(cost, 2),
            "optimization": opt_plan
        })

    # 3. Hardware Calculation
    hardware_data = []
    total_hardware_cost = 0
    for hw in rule.required_hardware.all():
        # Standardize quantity: Assuming 2 hinges/rollers and 1 handle/lock per window pane.
        qty = 2 if 'hinge' in hw.type.lower() or 'roller' in hw.type.lower() else 1
        cost = qty * float(hw.cost_per_unit)
        total_hardware_cost += cost
        
        hardware_data.append({
            "name": hw.name,
            "type": hw.type,
            "quantity": qty,
            "cost": round(cost, 2)
        })
    
    # Total calculation aggregation
    total_cost = glass_cost + total_profile_cost + total_hardware_cost
    grand_total = total_cost * design.quantity

    return {
        "design": design,
        "glass": {
            "area_sqm": round(glass_area_sqm, 2),
            "cost": round(glass_cost, 2),
            "type": design.glass_type.type if design.glass_type else "None"
        },
        "profiles": profiles_data,
        "total_profile_cost": round(total_profile_cost, 2),
        "hardware": hardware_data,
        "total_hardware_cost": round(total_hardware_cost, 2),
        "unit_total_cost": round(total_cost, 2),
        "grand_total": round(grand_total, 2)
    }

@login_required
def design_result(request, pk):
    """
    Displays the calculation results, material bill, and total cost breakdown.
    """
    design = get_object_or_404(WindowDesign, pk=pk, user=request.user)
    calc_results = calculate_materials(design)
    
    return render(request, 'planner/design_result.html', {'results': calc_results})

@login_required
def download_pdf(request, pk):
    """
    Endpoint mapping to PDF generation.
    """
    design = get_object_or_404(WindowDesign, pk=pk, user=request.user)
    results = calculate_materials(design)
    buffer = generate_pdf_quotation(design, results)
    return FileResponse(buffer, as_attachment=True, filename=f"Quotation_{design.code}.pdf")

@login_required
def download_excel(request, pk):
    """
    Endpoint mapping to Excel BOQ generation.
    """
    design = get_object_or_404(WindowDesign, pk=pk, user=request.user)
    results = calculate_materials(design)
    buffer = generate_excel_boq(design, results)
    return FileResponse(buffer, as_attachment=True, filename=f"BOQ_{design.code}.xlsx")
