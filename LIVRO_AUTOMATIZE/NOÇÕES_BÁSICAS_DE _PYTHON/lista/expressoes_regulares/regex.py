import re
try:
    numero = '(333) 456-5454'
    teste = re.compile(r'(\(\d{3}\)) (\d{3}-\d{4})')
    match_obj = teste.search(numero)
    print(match_obj.group())
    raise Exception("DEU ERRO")
except  Exception as erro:
    print(f"{erro}")
      
    