def optimize_cutting(cut_lengths, standard_bar_length=6000):
    """
    Greedy algorithm (First-Fit Decreasing) for 1D cutting stock optimization.
    Determines how to cut pieces from standard commercial profiles.
    
    Args:
        cut_lengths (list of int/float): The lengths of the pieces needed (in mm).
        standard_bar_length (int/float): The standard length of a raw material bar (in mm). Defaults to 6000mm (6m).
    
    Returns:
        dict: Optimization statistics including the exact cutting plan per bar, 
              number of bars required, and calculated waste percentage.
    """
    if not cut_lengths:
        return {"bars_required": 0, "cutting_plan": [], "waste_percentage": 0}

    # First-Fit Decreasing: Sort lengths in descending order to pack largest items first
    sorted_lengths = sorted(cut_lengths, reverse=True)
    
    # Each bar is represented as a dictionary tracking its remaining capacity and assigned cuts
    bars = []
    
    for length in sorted_lengths:
        if length > standard_bar_length:
            raise ValueError(f"Cut length {length}mm exceeds standard bar length {standard_bar_length}mm.")
            
        placed = False
        # Try to place the cut into an existing allocated bar
        for bar in bars:
            if bar['remaining'] >= length:
                bar['cuts'].append(length)
                bar['remaining'] -= length
                placed = True
                break
                
        # If it didn't fit anywhere, allocate a brand new bar
        if not placed:
            bars.append({
                'id': len(bars) + 1,
                'cuts': [length],
                'remaining': standard_bar_length - length
            })
            
    total_bars = len(bars)
    total_used_material = sum(cut_lengths)
    total_raw_material = total_bars * standard_bar_length
    
    waste_percentage = 0
    if total_raw_material > 0:
        waste_percentage = ((total_raw_material - total_used_material) / total_raw_material) * 100

    return {
        "bars_required": total_bars,
        "standard_bar_length": standard_bar_length,
        "total_used_material": total_used_material,
        "total_raw_material": total_raw_material,
        "waste_percentage": round(waste_percentage, 2),
        "cutting_plan": bars,
    }
