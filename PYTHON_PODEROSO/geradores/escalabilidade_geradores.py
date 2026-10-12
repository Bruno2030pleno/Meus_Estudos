# numeros = [2,3,5,6]
# i = iter(numeros)
# for v in i:
#    print(next(v))

# -------------------------------------------

# def fet_squares(MAX_ROOT):
#     squares = []
#     for i in range(MAX_ROOT):
#         squares.append(i**2)  
#     return squares
# MAX = 10
# for squere in fet_squares(MAX):
#     print(squere)

# def geradora(m):
#     for n in range(m):   
#        yield n ** 2
# max = 5
# for i in geradora(max):
#     print(i)    

@staticmethod
def nome_completo(nome, sobre):
    return f"seu nome {nome} e sobre nome {sobre}"
print(nome_completo('jose Bruno', 'nobre'))