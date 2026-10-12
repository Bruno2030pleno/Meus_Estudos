
# class caneta:
#     def __init__(self, cor):
#         self._cor = cor
    
#     @property    
#     def tinta(self):
#         return self._cor
    
#     @tinta.setter
#     def cozinha(self, valor):
#         if valor == 'rosa':
#             raise ValueError('nao aceito essa cor')
#         self._cor = valor
# try:
#     corr = caneta("azul")
#     corr.cozinha = 'rosa'
#     print(corr.cozinha) 
# except Exception as c:
#     print(f"ERRO cor nao suportada {c}")    

# ===================================================

# O PYTHON TEM VÁRIOS ITERADORES
# sep = range(3)
# for i in sep:
#     print(i)    

number = [1,2,3]
big_numbers = [10, 13, 300]

def double(n):
    return 2 * n
def is_even(n):
    return n % 2 == 0

mapper = map(double, number)
for i in mapper:
    print(i)

filtered = filter(is_even, big_numbers)
for e in filtered:
    print(e)    

zipp = zip(number, big_numbers)
for b in zipp:
    print(b)    