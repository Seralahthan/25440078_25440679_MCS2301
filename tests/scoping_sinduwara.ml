# expect check: OK
# expect run --scope=static: 15
# expect run --scope=dynamic: 25
let x = 10 in
let fun f(y) = x + y in
let x = 20 in
f(5)