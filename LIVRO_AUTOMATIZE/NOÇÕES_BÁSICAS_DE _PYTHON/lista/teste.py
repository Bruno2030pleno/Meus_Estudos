# spam = ['cat', 'bat', 'rat', 'elephant']
# print('The ' + spam[-1] + ' is afraid of the ' + spam[-3] + '.')
# listafatia = ['brurno', 'lena', 'miguel', 344]
# numero = [122,3455,65]
# listafatia[0] = 'leninha'
# teste = numero * 3
# del listafatia[1]
# # print(f"esse e seu nome {listafatia[0]} escolha um numero {teste[2]} ")
# print(listafatia)

# print('Enter the name of cat 1:')
# cat_name_1 = input()
# print('Enter the name of cat 2:')
# cat_name_2 = input()
# print('Enter the name of cat 3:')
# cat_name_3 = input()
# print('Enter the name of cat 4:')
# cat_name_4 = input()
# print('The cat names are:')
# print(cat_name_1 + ' ' + cat_name_2 + ' ' + cat_name_3 + ' ' + cat_name_4)

# nome_dos_gatos = []
# while True:
#     nome = input("digite o nome do gato")
#     if nome == '':
#         break
#     nome_dos_gatos.append(nome)
#     print("nome adicionado")
# for nomes in nome_dos_gatos:
#     print('    ' + nomes)

# cat_names = []
# while True:
#     print('Enter the name of cat ' + str(len(cat_names) + 1) +
#       ' (Or enter nothing to stop.):')
#     name = input()
#     if name == '':
#         break
#     cat_names = cat_names + [name]  # List concatenation
# print('The cat names are:')
# for name in cat_names:
#     print('  ' + name)

# supplies = ['pens', 'staplers', 'flamethrowers', 'binders']
# for i in range(len(supplies)):
#    print('Index ' + str(i) + ' in supplies is: ' + supplies[i])
# NOME = '343'
# print(f"{NOME.upper().isalpha() }")
# print(f"{NOME.lower().isalnum()}")      

def is_phone_number(text):
    if len(text) != 12:  # Phone numbers have exactly 12 characters.
        return False
    for i in range(0, 3):  # The first three characters must be numbers.
       if not text[i].isdecimal():
            return False
    if text[3] != '-':  # The fourth character must be a dash.
        return False
    for i in range(4, 7): # The next three characters must be numbers.
       if not text[i].isdecimal():
            return False
    if text[7] != '-':  # The eighth character must be a dash.
        return False
    for i in range(8, 12):  # The next four characters must be numbers.
       if not text[i].isdecimal():
            return False
    return True

message = 'Call me at 415-555-1011 tomorrow. 415-555-9999 is my office.'
for i in range(len(message)):
    segment = message[i:i+12]
    if is_phone_number(segment):
        print('Phone number found: ' + segment)
print('Done')