# expect check: OK
# expect static: 12
# expect dynamic: 32

let x = 2 in
let fun add(y) = x + y in
let x = 22 in
add(10)