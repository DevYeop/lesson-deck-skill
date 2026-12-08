"""Find a phrase in a small list, ignoring case."""

import sys

lines = ["Morning tea", "Iced Coffee", "Apple juice"]
query = " ".join(sys.argv[1:]).strip().casefold()
for line in lines:
    if query and query in line.casefold():
        print(line)
