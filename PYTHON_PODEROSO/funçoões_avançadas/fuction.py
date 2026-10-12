def avancadas(n_2):
    c = [n for n in range(n_2) if n % 2 == 0]
    yield c
avancadas(3)        