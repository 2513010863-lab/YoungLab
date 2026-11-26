import math

def calculate(F,A,L0,E):
    if not all(math.isfinite(x) for x in (F,A,L0,E)) or F<0 or min(A,L0,E)<=0:
        raise ValueError('F debe ser no negativa; A, L₀ y E deben ser positivos y finitos.')
    sigma=F/A
    epsilon=sigma/E
    return dict(sigma=sigma,epsilon=epsilon,delta_L=epsilon*L0)
