idx = 0
p = []
variables = {}

"""
#ノードの定義
class Node:
    def dump(self,indent=0):
        pass

class Expr(Node):
    pass

class Stm(Node):
    pass

class Call(Stm):
    def __init__(self,func,args):
        self.func = func
        self.args = args
    
    def dump(self, indent=0):
        print("  " * indent + f"Call({self.func})")
        for x in self.args:
            x.dump(indent + 1)

class Block(Stm):
    def __init__(self,calls):
        self.calls = calls

    def dump(self, indent=0):
        print("  " * indent + "Block")
        for x in self.calls:
            x.dump(indent + 1)

class Do(Stm):
    def __init__(self,count,block):
        self.count = count
        self.block = block

class If(Stm):
    def __init__(self,expr,tb,fb=None):
        self.expr = expr
        self.tb = tb
        self.fb = fb

class Num(Expr):
    def __init__(self,num):
        self.num = num

    def dump(self, indent=0):
        print("  " * indent + f"Num({self.num})")

class Var(Expr):
    def __init__(self,name):
        self.name = name

    def dump(self, indent=0):
        print("  " * indent + f"Var({self.name})")

class BinaryOp(Expr):
    def __init__(self,left,op,right):
        self.op = op
        self.left = left
        self.right = right

    def dump(self, indent=0):
        print("  " * indent + f"BinaryOp({self.op})")
        self.left.dump(indent + 1)
        self.right.dump(indent + 1)
"""

def calculate(s):
    global idx,p
    idx = 0
    p = []
    E(s)
    return p

def E(s):
    global idx
    next = s[idx]
    T(s)
    while idx < len(s):
        next = s[idx]
        if ((next.value != "+") and (next.value != "-")):break
        idx += 1
        T(s)
        p.append(next.value)

def T(s):
    global idx
    next = s[idx]
    F(s)
    while idx < len(s):
        next = s[idx]
        if ((next.value != "*") and (next.value != "/")): break
        idx += 1
        F(s)
        p.append(next.value)

def F(s):
    global idx
    next = s[idx]
    if (next.value == "("):
        idx += 1
        E(s)
        next.value = s[idx]
        if (next.value == ")"):
            idx += 1
    elif (next.value.isdigit()):
        p.append(next.value)
        idx += 1
    else:
        p.append(next.value)
        idx += 1

"""
test = "( ( 1 + 2 ) * 3 + 4 ) * 5"
def parse_binary_expr(arg):
    r_p = calculate(arg)
    stack = []
    print(r_p)
    for x in r_p:
        if (x == "+" or x == "-" or x == "*" or x == "/"):
            a = stack.pop()
            b = stack.pop()
            stack.append(BinaryOp(b,x,a))
        else:
            if x.isdigit():
                stack.append(Num(int(x)))
            if x in variables:
                stack.append(Var(x))
    return stack.pop()

bo = parse_binary_expr(test)
bo.dump()
"""