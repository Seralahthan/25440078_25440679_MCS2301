# The argument of the call f(2 is never closed: ')' is expected at the
# end of the input (line 5, column 1)
# expect ast: PARSE ERROR at 5:1
let fun f(x) = x + 1 in f(2
