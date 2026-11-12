"""Explicit source-backed light counts; default legacy layouts remain separate."""
def mullion_offsets(width,light_count):
    if width<=0 or light_count not in (2,3):raise ValueError('Positive width and two/three lights required')
    return [-width/2]+[-width/2+width*i/light_count for i in range(1,light_count)]+[width/2]
