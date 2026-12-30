# Static vs dynamic scoping: x is bound again before f is called
# expect ast: (let x 10 (fun f y (+ x y) (let x 20 (call f 5))))
# expect check: OK
# expect static: 15
# expect dynamic: 25
let x = 10 in
let fun f(y) = x + y in
let x = 20 in
f(5)
