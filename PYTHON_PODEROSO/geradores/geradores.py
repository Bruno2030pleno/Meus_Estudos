class Squareiterador:
    def __init__(self, max_root_values):
        self.max_root_values = max_root_values
        self.current_root_values = 0
    
    def __iter__(self):
        return self
    
    def __next__(self):
        if self.current_root_values >= self.max_root_values:
            raise StopIteration
        square_values = self.current_root_values ** 2
        self.current_root_values += 1
        return square_values
try:
    for square in Squareiterador(3):
        print(square)
except Exception as t:
    print(f"erro {t}")

        