# _NO_DEFAULT = object()
# def next(it,default=_NO_DEFAULT):
#     try:
#         return it.__next__()
#     except StopIteration:
#         if default is _NO_DEFAULT:
#             raise
#         return default

# class Iniquelist:
#     def __init__(self, items):
#         self.items = []
#         for item in self.items:
#             self.append(item)
#     def append(self, item):
#         if item not in self.items:
#             self.items.append(item)
#     def __getitem__(self, index):
#         return self.items[index]

# u = Iniquelist(2)   
# u.items
# [3,53,24,534]
# r = iter(u)
# for i in r:
#     print(i)
            
class Iniquelist(list):
    def __init__(self, items):
        self.items = []
        for item in self.items:
            self.append(item)
    def append(self, item):
        if item not in self.items:
            self.items.append(item)       
            super().append(item)
u = Iniquelist([3,45,32,4])   
u.items
[3,53,24,534]
r = iter(u)
for i in r:
    print(i)   