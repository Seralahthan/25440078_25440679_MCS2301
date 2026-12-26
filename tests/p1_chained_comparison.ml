# Comparisons are non-associative, so a second comparison operator
# after "1 <= 2" is a parse error (at the '!=' on line 4, column 8)
# expect ast: PARSE ERROR at 4:8
1 <= 2 != 3
