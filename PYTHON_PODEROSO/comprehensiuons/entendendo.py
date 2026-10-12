# lista = ['manana', 'manga', 'abacate']
# l = [n for n in lista]
# print(l)

# b = {n: 'x' * n for n in range(5)}
# print(b)

# f = dict()
# for n in range(5):
#     f[n] = 'e' * n
# print(f)

# lista = [11, 33, 44]
# lista_de_presco = []
# for i in lista:
#     lista_de_presco.append(i * 2)
# print(lista_de_presco)

# listas = [n * 2 for n in lista]
# print(listas)
# l = ['bruno', 'gato', 'miguel']
# n = [9, -1, -4, 30, 11,-3]
# def qualquer(s):
#     return 'nome ' + s
# lista = [2*m+3 for m in range(10, 20, 2)]
# lista1 = [abs(num) for num in n]
# lista2 = [10 - x for x in n]
# remove = [qualquer(pet) for pet in l]
# print(lista1)
# print(lista)
# print(lista2)
# print(remove)
# def c(d):
#     return d * 10
# comprihensions = [c(n) for n in range(2) if n % 2 == 0]
# print(comprihensions)

# for n in range(4):
#     if n % 2 == 0:
#         print(n)

# def is_palindrome(s):
#     return s == s[::1]
# pets = ['gato','cachorro','leao','ddd', 'dwd', 'wdff']
# n = [9, -1, -4, 20, 11, -3]
# w = ['bruno', 'lena', 'miguel']

# t = [n*2 for n in n if n % 2 == 0]
# print(t)

# pe = [pet.upper() for pet in pets if len(pet) == 4]
# print(pe)

# nn = [nss for nss in n if nss > 19]
# print(nn)

# g = [ws for ws in pets if is_palindrome(ws)]
# print(g)

# colors = ['orange', 'purple', 'pink']
# toys = ['bike', 'basketball', 'sketebord', 'doll']
# a = [color + ' ' + toy for color in colors for toy in toys]
# print(a)

# aninhados

# build_colors_toys = []
# for color in colors:
#     for toy in toys:
#         build_colors_toys.append(color + ' ' + toy)
# print(build_colors_toys[0])
# print(build_colors_toys[1])

# comprehemsions e geradores

# square = [n*n for n in range(10)]
# print(square)

# colors = ['orange', 'purple', 'pink']
# toys = ['bike', 'basketball', 'sketebord', 'doll']

# C = [color + ' ' + toy for toy in toys for color in colors]
# print(C,'\n')

# preco_do_sushi = {'uramaki': 15.99, 'maki': 14.99, 'temaki': 21.99}
# gramas = {'uramaki': 100, 'maki': 80, 'temaki': 200}

# nome_e_grama = [grama for grama in gramas.values() if grama > 90]
# print(nome_e_grama)

# VARIOS FILTROS 
# numbers = [10, -10, 20, 3, 88, -99]
# add_positive = [num for num in numbers if num >  0 and num % 2 == 1] 
# print(add_positive)

# numbers = [10, -10, 20, 3, 88, -99]
# add_positive = [num for num in numbers if num % 2 == 0 or num % 3 == 0] 
# print(add_positive)

# quando a logica da filtragem é complexa ou não óbvia

# numbers = [9, -1, -4, 20, 11, -3]
# def is_numbers(num):
#     return num % 2 == 0 or num % 3 == 0
# n = [num for num in numbers if is_numbers(num)]
# print(n)
# n = [189, 100, 30, 368, 200, 60]
# def d(m):
#     yield m + n
# -----------------------------------------------------
# COMPREHENSIONS E GERADORES
# square = (n*n for n in range(6))
# print(type(square))


# def geradora(n):
#     for r in range(n):
#         yield r * r
# m = geradora(square)        
# print(m)

# dicionarios, conjutos e tuplas

# class studant:
#     def __init__(self, nome, gpa, major):
#         self.nome = nome
#         self.gpa = gpa
#         self.major = major
# # d = {studant.nome, studant.gpd, studant.major}
# dados = {'bruno': 3.4, 'lena':6, 'miguel': 8}
# f = [notas for notas in dados.values() if notas < 4]
# print(f)      

