from physics import calculate
MATERIALS={'Aluminuros nanoestructurados':180e9,'Biocompuesto PLA':4.22e9}

def run_simulation(params):
    """Entradas y salidas en SI; devuelve registros estructurados."""
    F,A,L0=(float(params[k]) for k in ('F','A','L0'))
    materials=params.get('materials',MATERIALS)
    return [dict(material=m,E=E,F=F,A=A,L0=L0,**calculate(F,A,L0,E)) for m,E in materials.items()]
