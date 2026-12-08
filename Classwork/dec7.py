def f(n):
    if n <=-5:
        return
    else:
        print(abs(n))
        f(n-1)
f(5)
def f(n):
    if n <= 0:
        return

    print(2 * n)
    f(n - 1)
    print(2 * n - 1)
f(5)
def g(s):
    if len(s) == 0:
        return
    print(s[0])
    g(s[1:])
g("abcd")