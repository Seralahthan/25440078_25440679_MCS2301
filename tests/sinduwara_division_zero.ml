# expect ast: (/ 10 (- 5 5))
# expect check: OK
# expect static: RUNTIME ERROR: division by zero
# expect dynamic: RUNTIME ERROR: division by zero

10 / (5 - 5)