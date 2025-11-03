import re

def keyword_search(text, keyword):
    matches = []
    for i, line in enumerate(text.splitlines()):
        if keyword.lower() in line.lower():
            matches.append({"lineNumber": i+1, "line": line})
    return matches

def regex_search(text, pattern):
    matches = []
    regex = re.compile(pattern)
    for i, line in enumerate(text.splitlines()):
        if regex.search(line):
            matches.append({"lineNumber": i+1, "line": line})
    return matches
