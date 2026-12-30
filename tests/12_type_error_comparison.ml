# != needs two operands of the same type
# expect ast: (!= 1 true)
# expect check: TYPE ERROR: operator != requires matching operand types
1 != true
