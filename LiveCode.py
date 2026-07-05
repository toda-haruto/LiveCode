import re
import math
import turtle
import tkinter as tk
from dataclasses import dataclass
from calc_module_ast import variables,calculate

root = tk.Tk()
root.title("LiveCode")

#変数定義
pc = 0
code = ""
codes = []
asts = []
token_specification = [
    ('NUM', r'\d+'), # 整数
    ('ID', r'[A-Za-z_]\w*'), # 識別子 (変数名など)
    ('EQ', r'=='),
    ('NE', r'!='),
    ('LE', r'<='),
    ('GE', r'>='),
    ('LT', r'<'),
    ('GT', r'>'),
    ('PLUS', r'\+'), # 加算
    ('MINUS', r'-'), # 減算
    ('MULT', r'\*'), # 乗算
    ('DIV', r'/'), # 除算
    ('LPAREN', r'\('), # 左括弧
    ('RPAREN', r'\)'), # 右括弧
    ('LBRACKET', r'\['),# 左のブロックの括弧
    ('RBRACKET', r'\]'),# 右のブロックの括弧
    ('SKIP', r'[ \t]+'), # 空白とタブ (スキップ用)
    ('MISMATCH', r'.'), # 未定義の文字
]
func_list = ["FD","LET","RIGHT","DO","IF","DEF"]
virtural_variables = {}

#トークンの定義
@dataclass
class Token:
    type: str
    value: str
    def __repr__(self):
        return f"({self.type}, \"{self.value}\")"

#ノードの定義
class Node:
    def dump(self,indent=0):
        pass

class Expr(Node):
    pass

class Stm(Node):
    pass

class Call(Stm):
    def __init__(self,func,args,line_no):
        self.func = func
        self.args = args
        self.line_no = line_no
    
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
    
    def dump(self, indent=0):
        print(" " * indent + "Do {\n" + "loops = ",end="")
        self.count.dump(indent)
        self.block.dump(indent)
        print("}")

class If(Stm):
    def __init__(self,expr,tb,fb=None):
        self.expr = expr
        self.tb = tb
        self.fb = fb
    
    def dump(self, indent=0):
        print(" " * indent + "If ")
        self.expr.dump(indent)
        print("{")
        self.tb.dump(indent)
        if (self.fb != None):
            self.fb.dump(indent)
        print("}")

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

#仮想turtle(ライブ評価用)
class VirtualTurtle:
    def __init__(self):
        self.x = 0.0
        self.y = 0.0
        self.heading = 0.0

    def reset(self):
        self.x = 0.0
        self.y = 0.0
        self.heading = 0.0
    
    def fd(self,value):
        rad = math.radians(self.heading)
        self.x += value * math.cos(rad)
        self.y += value * math.sin(rad)
        self.x = round(self.x, 2)
        self.y = round(self.y, 2)
    
    def right(self,value):
        self.heading -= value
        while self.heading < 0:
            self.heading += 360

#字句解析およびASTの生成
def parse():
    global code,codes,pc,asts,variables
    pc = 0
    code = tf.get("1.0","end").rstrip()
    codes = code.split("\n")
    code_end = len(codes)
    variables = {}
    asts = []
    while pc < code_end:
        try:
            asts.append(generate_ast(codes[pc]))
            pc += 1
        except:
            #ta.config(state="normal")
            #ta.delete("1.0", tk.END)
            #ta.insert(tk.END, f"SyntaxError: {e}\n")
            #ta.config(state="disabled")
            break

def button_run():
    parse()
    run()

#実行関数
def run():
    turtle_reset(t)
    for ast in asts:
        interpret(ast)

    #デバッグ用
    #for ast in asts:
    #    ast.dump()


#GUIの定義
menu_frame = tk.Frame(root, height=20)
tf = tk.Text(root, width = 40, height = 20)
ta = tk.Text(root, width = 50, height = 20)
ta.config(state="disabled")
Terminal = tk.Text(root, width = 80, height = 5)
btn_run = tk.Button(menu_frame, text="Run", command=button_run)
btn_run.pack(side="left", padx=5, pady=5)
canvas = tk.Canvas(root, width=400, height=400, bg="white")
screen = turtle.TurtleScreen(canvas)
t = turtle.RawTurtle(screen)
t.speed(0)
vt = VirtualTurtle()

#GUIの配置
menu_frame.grid(row=0, column=0, columnspan=2, sticky="ew")
tf.grid(row=1, column=0, sticky="nsew")
ta.grid(row=1, column=1, sticky="nsew")
Terminal.grid(row=2, column=0, columnspan=2, sticky="nsew")
canvas.grid(row=1, column=2, rowspan=2, sticky="nsew")

#言語の実装
#字句解析
def tokenize(line):
    global token_specification
    tok_regex = '|'.join(f'(?P<{name}>{pattern})' for name, pattern in token_specification)
    tokens = []
    for mo in re.finditer(tok_regex, line):
        kind = mo.lastgroup
        value = mo.group()
        if kind == 'SKIP':
            continue
        elif kind == 'MISMATCH':
            raise RuntimeError(f'Unexpected character: {value}')
        else:
            tokens.append(Token(kind, value))
    return tokens

#2項以上の式の解析
def parse_binary_expr(arg):
    exprs = []
    for x in arg:
        exprs.append(x.value)
    r_p = calculate(exprs)
    stack = []
    for x in r_p:
        if x in {"+", "-", "*", "/"}:
            if len(stack) < 2:
                raise SyntaxError("invalid expression")
            a = stack.pop()
            b = stack.pop()
            stack.append(BinaryOp(b,x,a))
        else:
            if x.isdigit():
                stack.append(Num(int(x)))
            stack.append(Var(x))
    if len(stack) != 1:
        raise SyntaxError("invalid expression")
    return stack.pop()

#式の解析
def parse_expr(arg):
    if len(arg) == 0:
        raise SyntaxError("empty expr")
    if len(arg) == 1:
        if arg[0].value.isdigit():
            return Num(int(arg[0].value))
        return Var(arg[0].value)
    return parse_binary_expr(arg)

def parse_call(tokens):
    if not tokens:
        return None
    func = tokens[0].value
    args = []
    for arg in tokens[1:]:
        args.append(parse_expr([arg]))
    if func in func_list:
        return Call(func,args,pc)
    else:
        raise NameError(f"function '{func}' is not defined")

#do文の解析
def parse_do(tokens):
    global pc,codes
    tmp_pc = pc + 1
    expr_tokens = tokens[1:]
    if (tokens[-1].type=='LBRACKET'):
        expr_tokens = tokens[1:-1]
    loops = parse_expr(expr_tokens)
    calls = []
    count = 1
    mode = False
    while count > 0:
        tmp = tokenize(codes[tmp_pc])
        tmp_pc += 1
        for x in tmp:
            if (x.type=='LBRACKET'):
                count += 1
            elif (x.type=='RBRACKET'):
                count -= 1
                if count == 0:
                    mode = True
                    break
        tmp = parse_statement(tmp)
        if tmp != None:
            calls.append(tmp)
        if mode:
            break
    pc = tmp_pc - 1
    return Do(loops,Block(calls))

#if文の解析
def parse_if(tokens):
    global pc,codes
    left = parse_expr([tokens[1]])
    op = tokens[2].value
    right = parse_expr([tokens[3]])
    tf = BinaryOp(left,op,right)
    tb = []
    fb = []
    tmp_pc = pc + 1
    count = 1
    mode = False
    while count > 0:
        tmp = tokenize(codes[tmp_pc])
        tmp_pc += 1
        for x in tmp:
            if (x.type=='LBRACKET'):
                count += 1
            elif (x.type=='RBRACKET'):
                count -= 1
                if count == 0:
                    mode = True
                    break
        tmp = parse_statement(tmp)
        if tmp != None:
            tb.append(tmp)
        if mode:
            break
    tmp = tokenize(codes[tmp_pc-1])
    if(len(tmp) >= 2 and tmp[0].type == 'RBRACKET' and tmp[1].value == "ELSE"):
        count = 1
        mode = False
        while count > 0:
            tmp = tokenize(codes[tmp_pc])
            tmp_pc += 1
            for x in tmp:
                if (x.type=='LBRACKET'):
                    count += 1
                elif (x.type=='RBRACKET'):
                    count -= 1
                    if count == 0:
                        mode = True
                        break
            tmp = parse_statement(tmp)
            if tmp != None:
                fb.append(tmp)
            if mode:
                break
    pc = tmp_pc - 1
    return If(tf,Block(tb),Block(fb))

def parse_let(tokens):
    if len(tokens) < 3:
        raise SyntaxError("LET syntax: LET x value")
    name = tokens[1].value
    expr = parse_expr(tokens[2:])
    return Call("LET", [Var(name), expr],pc)

def parse_statement(tokens):
    if not tokens:
        return None
    if tokens[0].value == "DO":
       return parse_do(tokens)
    elif tokens[0].value == "IF":
       return parse_if(tokens)
    elif tokens[0].value == "LET":
        return parse_let(tokens)
    elif tokens[0].type in ('LBRACKET', 'RBRACKET'):
        return None
    else:
       return parse_call(tokens)

def interpret(ast):
    if isinstance(ast,Call):
        exec_call(ast)
    elif isinstance(ast,Do):
        exec_do(ast)
    elif isinstance(ast,If):
        exec_if(ast)

def eval_expr(expr):
    if isinstance(expr, Num):
        return expr.num

    elif isinstance(expr, Var):
        if expr.name not in variables:
            raise RuntimeError(f"Undefined variable: {expr.name}")
        return variables[expr.name]
    
    elif isinstance(expr, BinaryOp):
        left = eval_expr(expr.left)
        right = eval_expr(expr.right)
        op = expr.op
        if op == "+":
            return left + right
        elif op == "-":
            return left - right
        elif op == "*":
            return left * right
        elif op == "/":
            return left / right
        elif op == "==":
            return left == right
        elif op == "!=":
            return left != right
        elif op == "<":
            return left < right
        elif op == "<=":
            return left <= right
        elif op == ">":
            return left > right
        elif op == ">=":
            return left >= right
        else:
            raise RuntimeError(f"Unknown operator: {op}")
    else:
        raise RuntimeError(f"Unknown expression: {expr}")
    
def exec_call(ast):
    func = ast.func
    args = ast.args
    if func == "FD":
        do_fd(args)
    elif func == "LET":
        do_let(args)
    elif func == "RIGHT":
        do_right(args)
    else:
        raise RuntimeError(f"Unknown function: {ast.func}")

def do_fd(args):
    value = eval_expr(args[0])
    t.fd(value)

def do_let(args):
    if len(args) != 2 or not isinstance(args[0], Var):
        raise RuntimeError("LET syntax error")
    var = args[0].name
    value = eval_expr(args[1])
    variables[var] = value

def do_right(args):
    value = eval_expr(args[0])
    t.right(value)

def exec_do(ast):
    loop = eval_expr(ast.count)
    if not isinstance(loop, int):
        raise RuntimeError("DO count must be an integer")
    while loop > 0:
        for block_ast in ast.block.calls:
            interpret(block_ast)
        loop -= 1

def exec_if(ast):
    tf = eval_expr(ast.expr)
    if tf:
        for block_ast in ast.tb.calls:
            interpret(block_ast)
    elif ast.fb is not None:
        for block_ast in ast.fb.calls:
            interpret(block_ast)

def generate_ast(line):
    tokens = tokenize(line)
    return parse_statement(tokens)

#評価関数の実行
def live_eval():
    ta.config(state="normal")
    ta.delete("1.0", tk.END)
    vt.reset()
    parse()
    for ast in asts:
        try:
            text = eval_line(ast)
        except:
            break
        if text:
            ta.insert(tk.END, text + "\n")
        else:
            ta.insert(tk.END, "\n")

    ta.config(state="disabled")

#評価関数
def eval_line(ast):
    text = ""
    if isinstance(ast,Call):
        text = eval_call(ast)
    elif isinstance(ast,Do):
        text = eval_do(ast)
    elif isinstance(ast,If):
        text = eval_if(ast)
    return text

def eval_call(ast):
    text = ""
    func = ast.func
    args = ast.args
    if func == "FD":
        text = eval_fd(args)
    elif func == "LET":
        text = eval_let(args)
    elif func == "RIGHT":
        text = eval_right(args)
    return text

def eval_do(ast):
    loop = v_eval_expr(ast.count)
    if not isinstance(loop, int):
        return ""
    text = f"Do (loops = {loop}) " + "{\n"
    for block_ast in ast.block.calls:
        text += eval_line(block_ast) + "\n"
    return text + "}"

def eval_if(ast):
    tf = v_eval_expr(ast.expr)
    if not isinstance(tf, bool):
        return ""
    text = f"If ({tf}) " + "{\n"
    for block_ast in ast.tb.calls:
        text += eval_line(block_ast) + "\n"
    if ast.fb is not None:
        text += "} Llse {\n"
        for block_ast in ast.fb.calls:
            text += eval_line(block_ast) + "\n"
    return text + "}"

def eval_fd(args):
    position = (vt.x,vt.y)
    value = v_eval_expr(args[0])
    if value == None:
        return ""
    vt.fd(value)
    return f"FD : {value} | h = {vt.heading} | ({position}) -> ({vt.x},{vt.y})"

def eval_let(args):
    if len(args) != 2 or not isinstance(args[0], Var):
        return ""
    var = args[0].name
    value = v_eval_expr(args[1])
    if value == None:
        return ""
    virtural_variables[var] = value
    return f"LET : {var} = {value}"

def eval_right(args):
    heading = vt.heading
    value = v_eval_expr(args[0])
    if value == None:
        return ""
    vt.right(value)
    return f"RIGHT : {value} | heading = {heading} -> {vt.heading}"

def v_eval_expr(expr):
    if isinstance(expr, Num):
        return expr.num

    elif isinstance(expr, Var):
        if expr.name not in virtural_variables:
            return None
        return virtural_variables[expr.name]
    
    elif isinstance(expr, BinaryOp):
        left = v_eval_expr(expr.left)
        right = v_eval_expr(expr.right)
        if (left == None) or (right == None):
            return None
        op = expr.op
        if op == "+":
            return left + right
        elif op == "-":
            return left - right
        elif op == "*":
            return left * right
        elif op == "/":
            return left / right
        elif op == "==":
            return left == right
        elif op == "!=":
            return left != right
        elif op == "<":
            return left < right
        elif op == "<=":
            return left <= right
        elif op == ">":
            return left > right
        elif op == ">=":
            return left >= right
        else:
            return None
    else:
        return None

#turtleのリセット
def turtle_reset(t):
    if t != None:
        t.clear()
        t.penup()
        t.home()
        t.pendown()
        t.setheading(0)

live_eval_job = None

def on_key_release(event):
    global live_eval_job
    if live_eval_job is not None:
        root.after_cancel(live_eval_job)
    live_eval_job = root.after(300, live_eval)

#イベントの設定
tf.bind("<KeyRelease>", on_key_release)

#btn_eval = tk.Button(menu_frame, text="Eval", command=live_eval)
#btn_eval.pack(side="right",padx=5,pady=5)

root.mainloop()