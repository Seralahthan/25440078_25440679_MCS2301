# Static vs dynamic scoping: add is called from inside another function
# expect ast: (let x 3 (fun add y (+ x y) (fun wrapper x (call add 10) (call wrapper 100))))
# expect check: OK
# expect static: 13
# expect dynamic: 110
let x = 3 in
let fun add(y) = x + y in
let fun wrapper(x) = add(10) in
wrapper(100)
