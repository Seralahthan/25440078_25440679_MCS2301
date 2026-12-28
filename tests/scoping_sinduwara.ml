# expect check: OK
# expect static: 15
# expect dynamic: 25

let x = 10 in
let fun f(y) = x + y in
let x = 20 in
f(5)