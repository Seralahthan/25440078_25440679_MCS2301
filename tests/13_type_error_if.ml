# Branches of an if have different types
# expect ast: (if true 10 false)
# expect check: TYPE ERROR: if branches have types int and bool
if true then 10 else false
