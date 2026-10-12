def matching_from_file(path, pattern):
    with open(path) as handle:
        for line in handle:
            if pattern in line:
                yield line.rstrip('\n')

def parse_log_records(lines):
    for line in lines:
        level, message = line.split(':', 1)
        print(level, message)    



def lines_from_files(path):
    with open(path) as handle:
        for line in handle:
            yield line.strip('\n')
def matching_lines(lines, pattern):
    for line in lines:
        if pattern in line:
            yield line
    lines = lines_from_files("log.txt")
    matching = matching_lines(lines, 'WARNING')
    for line in matching:
        print(line)         
lines_from_files('path')
matching_lines('lines', 'pattern')
