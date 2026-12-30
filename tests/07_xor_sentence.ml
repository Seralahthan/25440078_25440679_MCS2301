# Test sentence 2 (Construct A): xor binds tighter than or, looser than and
# true or (false xor (true and false)) = true
# expect ast: (or true (xor false (and true false)))
# expect check: OK
# expect static: true
# expect dynamic: true
true or false xor true and false
