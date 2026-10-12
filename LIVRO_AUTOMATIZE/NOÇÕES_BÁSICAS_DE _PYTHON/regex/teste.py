import re
# teste = re.compile(r"\d{5}-\d{4}")
# tel = teste.search("84576-7485")
# print(tel.group())

# import logging 
# try:
#     logging.basicConfig(level=logging.DEBUG)
#     teste = re.compile(r"|bru|nolena")
#     t = teste.findall("lenabrunonolindo")
#     logging.info("elgo de errado")
#     print(t)
# except IndexError:
#     print("no such group")    


# pattern = re.compile(r'(\d{3})-(\d{3})-(\d{4})')  # This regex has no groups.
# teste = pattern.findall('Cell: 415-555-9999 Work: 212-555-0000')
# print(teste)


# vowel_pattern = re.compile(r'[a-zA-Z]\S')
# teste = vowel_pattern.findall('RoboCop eats BABY FOOD3456SDDzc.')
# print(teste)
# pattern = re.compile(r'\d+\s\w+')
# TESTE = pattern.findall('12 drummers, 11 pipers, 10 lords, 9 ladies, 8 maids,\
# 7 swans, 6 geese, 5 rings, 4 birds, 3 hens, 2 doves, 1 partridge')
# print(TESTE)


# PATTERN =  re.compile(r"\d+\s\w+")
# string = PATTERN.findall("232 bruno ,34 4lena")
# print(string)

# import re
# pattern = re.compile(r'42!?')
# pattern.search('42!')
# teste = pattern.search('42')
# print(teste)

# pattern = re.compile(r'(\d{3}-)?\d{3}-\d{4}')
# match1 = pattern.search('My number is 415-555-4242')
# print(match1.group())

# texto = "br4uno e4 lin4do m3as tem um numero escondido"
# ree = re.compile(r"\w\d")
# teste = ree.findall(texto)
# print(teste)
from contextlib import closing
import json
def loop():
    lista = []
    while True:
        dicionario = {}
        entrada_1 = input("digite seu nome: ou enter para sair")
        if entrada_1 == "":
            break
        entrada_2 = input("digite sua idade:")
        dicionario['nome'] = entrada_1
        dicionario['idade'] = entrada_2 
        lista.append(dicionario)
        print(lista)
    with open('nome.json', 'w', encoding='utf-8') as A:
        json.dump(lista, A)
loop()        
