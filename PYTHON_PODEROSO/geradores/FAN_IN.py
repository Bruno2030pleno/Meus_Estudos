#  FAN-OUT
def lines_from_files(path):
    with open(path) as handle:
        for line in handle:
            yield line.strip('\n')

def matching_lines(lines, pattern):
    for line in lines:
        if pattern in line:
            yield line
lines = lines_from_files("vendas.txt")
matching = matching_lines(lines, 'WARNING')
for line in matching:
    print(line)         

def words_in_text(lines):
    for line in lines:
        for wold in line.split():
            
            yield wold
poem_lines = lines_from_files('vendas.txt')
poem_words = words_in_text(poem_lines)
for wold in poem_words:
    print(wold)

# FAN-IN
def hause_records(lines):
    record = {}
    for line in lines:
        if line == '':
            yield record
            record = {}
            continue
        key, values = line.split()
        record[key] = values
    yield record
