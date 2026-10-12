from pathlib import Path, PosixPath
# Path('spam', 'bacon', 'eggs')
# PosixPath('spam/bacon/eggs')
# teste = str(Path('spam', 'bacon', 'eggs'))
# print(teste)


# from pathlib import Path
# my_files = ['accounts.txt', 'details.csv', 'invite.docx']
# for filename in my_files:
#     print(Path(r'C:\Users\Al', filename))


# Path('spam') / 'bacon' / 'eggs'
# Path('spam/bacon/eggs')
# Path('spam') / Path('bacon/eggs')
# Path('spam/bacon/eggs')
# Path('spam') / Path('bacon', 'eggs')
# Path('spam/bacon/eggs')


# p = Path('/home/brunodev/VIKINGS_PYTHON/dados.txt')
# p.parent
# p.name
# p.stem
# p.suffix
# print(p.name)

# print(__file__)

# import os
# os.makedirs("/home/brunodev/novoDiretorio")


# from pathlib import Path
# Path("/home/brunodev/novoDiretorio").mkdir()


# from pathlib import Path
# Path.cwd()
# Path('/home/brunodev/novoDiretorio')

# print(Path.cwd().is_absolute())

# print(Path('spam/bacon/eggs').is_absolute())

# Path.cwd()

# from pathlib import Path
# p = Path('/home/brunodev/arquivos_Json/nome.py')
# Path('/home/brunodev')

# print(p.anchor)
# print(p.parent) 
# print(p.name)
# print(p.stem)
# print(p.suffix)
# print(p.drive)

# li = [1,1,3,3,4,2,4]
# l = []
# for n in li:
#     if n not in l: 
#         l.append(n)
#     print(set(l))
    
    
# from pathlib import Path
# win_dir = Path('C:/Windows')
# not_exists_dir = Path('C:/This/Folder/Does/Not/Exist')
# calc_file_path = Path('C:/Windows')
# ('/System32/calc.exe')
# print(win_dir.exists())
# True
# print(win_dir.is_dir())
# True
# print(not_exists_dir.exists())
# False
# print(calc_file_path.is_file())
# True
# print(calc_file_path.is_dir())
# False



# caminha = Path("/home/brunodev/caminho")
# if caminha.exists():
#     with open(caminha/"nomee.txt", 'r', encoding='utf-8') as arquivo:
#         teste = arquivo.readlines()
#         e = input("d")
#         teste.append(e)
#         print(teste)
#         with open(caminha/'nomee.txt', 'w', encoding='utf-8') as v:
#             for n in teste:
#                 v.write(n)
# else:
#     print("o caminho nao existe")    

# import shelve
# shelf_file = shelve.open('mydata')

# shelf_file['cats'] = ['Zophie', 'Pooka', 'Simon']
# shelf_file.close()
      