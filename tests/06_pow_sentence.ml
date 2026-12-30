# Test sentence 1: right-associative ^ (d1 = 8), left-associative -
# 2 ^ 3 ^ 2 = 2 ^ 9 = 512, then 512 - 4 - 8 = 500
# expect ast: (- (- (^ 2 (^ 3 2)) 4) (* 1 8))
# expect check: OK
# expect static: 500
# expect dynamic: 500
2 ^ 3 ^ 2 - 4 - 1 * 8
