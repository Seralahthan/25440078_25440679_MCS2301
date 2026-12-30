# MiniLang (MCS2301 Group Assignment)

| Member | Index number |
|---|---|
| V. Seralahthan | 25440078 |
| J.A.P.S Gunawardana | 25440679 |

**Variant:** d1 = 8, d2 = 9. `^` is right-associative; Construct A is `xor`, Construct B is `<=` and `!=`.

**Video:** https://youtu.be/aXsH8qOVPTI

Python 3.10 or later, standard library only.

## Commands

    python minilang.py ast FILE
    python minilang.py check FILE
    python minilang.py run FILE --scope=static
    python minilang.py run FILE --scope=dynamic

## Running the tests

    python run_tests.py                 # every .ml file under tests/, writes results.txt
    python run_tests.py tests/public    # public tests only
