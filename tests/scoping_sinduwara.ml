# expect check: OK
# expect static: 13
# expect dynamic: 110

let x = 3 in
let fun add(y) = x + y in
let fun wrapper(x) = add(10) in
wrapper(100)