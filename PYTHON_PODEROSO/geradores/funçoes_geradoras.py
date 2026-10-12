# FUNÇÕES GERADORAS
def n():
    b = 0
    while b < 4:
        yield b
        b += 1
    yield 42    
D = n()
for i in D:
    print(i)





