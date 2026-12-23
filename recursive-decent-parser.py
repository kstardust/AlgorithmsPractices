class Node:
    def eval(self):
        raise NotImplemented


class Value(Node):
    def __init__(self, value):
        self.value = value

    def eval(self):
        return self.value

    def __repr__(self):
        return f"Value ${self.value}"


class Symbol(Node):
    def __init__(self, name):
        self.name = name

    def eval(self):
        return globals()[self.name]

    def __repr__(self):
        return f"Symbol ${self.name}"


class FuncCall(Node):
    def __init__(self, func_sym):
        self.name = func_sym
        self.params = []

    def eval(self):
        return self.name.eval()(*[p.eval() for p in self.params])

    def push_param(self, param_ast):
        self.params.append(param_ast)

    def __repr__(self):
        return f"FuncCall {self.name}({len(self.params)} params)"


class BinaryNode(Node):
    def set_operands(self, left_opr, right_opr):
        self.left_opr = left_opr
        self.right_opr = right_opr


class UnaryOp(Node):
    def set_operands(self, opr):
        self.opr = opr


class Add(BinaryNode):
    def eval(self):
        return self.left_opr.eval() + self.right_opr.eval()


class Sub(BinaryNode):
    def eval(self):
        return self.left_opr.eval() - self.right_opr.eval()


class Mul(BinaryNode):
    def eval(self):
        return self.left_opr.eval() * self.right_opr.eval()


class Div(BinaryNode):
    def eval(self):
        return self.left_opr.eval() / self.right_opr.eval()


class Negate(UnaryOp):
    def eval(self):
        return -self.opr.eval()


class Positive(UnaryOp):
    def eval(self):
        return self.opr.eval()


class Parser:

    def __init__(self, input):
        self.input = input
        self.input_idx = 0

    def peek(self):
        if self.input_idx >= len(self.input):
            return None
        return self.input[self.input_idx]

    def consume(self):
        self.input_idx += 1

    def parse_expr(self):
        # expr: addsub
        return self.parse_addsub()

    def parse_muldiv(self):
        # muldiv: unary ( ('*' | '/') unary)*
        ast = self.parse_unary()
        input = self.peek()
        while input == "/" or input == "*":
            self.consume()

            if right_ast := self.parse_unary():
                if input == "/":
                    muldiv_ast = Div()
                elif input == "*":
                    muldiv_ast = Mul()
                muldiv_ast.set_operands(ast, right_ast)
                ast = muldiv_ast
                input = self.peek()
            else:
                raise ValueError("expect operand after '{input}'")

        return ast

    def parse_addsub(self):
        # addsub: muldiv ( ('+' | '-') muldiv)*
        ast = self.parse_muldiv()
        if ast is None:
            return None

        input = self.peek()
        while input == "+" or input == "-":
            self.consume()
            right_ast = self.parse_muldiv()

            if right_ast:
                if input == "+":
                    addsub_ast = Add()
                elif input == "-":
                    addsub_ast = Sub()
                addsub_ast.set_operands(ast, right_ast)
                ast = addsub_ast
            else:
                raise ValueError(f"expect operand after '{input}'")

            input = self.peek()

        return ast

    def parse_unary(self):
        # unary: ('+' | '-') unary | funcall
        input = self.peek()

        if input == "+" or input == "-":
            self.consume()
            if input == "+":
                unary_ast = Positive()
            elif input == "-":
                unary_ast = Negate()

            right_ast = self.parse_unary()
            if right_ast is None:
                raise ValueError(f"expect operand after '{input}'")

            unary_ast.set_operands(right_ast)
            return unary_ast

        return self.parse_call()

    def parse_call(self):
        # funcall: value ('(' (expr ','?)* ')')*
        ast = self.parse_value()
        if ast is None:
            return None

        while self.peek() == "(":
            self.consume()
            ast = FuncCall(ast)
            while param_ast := self.parse_expr():
                ast.push_param(param_ast)
                if self.peek() != ",":
                    break
                self.consume()

            if self.peek() != ")":
                raise ValueError(
                    f"expected ')' at the end of at the end of parameter list"
                )
            self.consume()

        return ast

    def parse_symbol(self):
        input = self.peek()
        if isinstance(input, str) and input.isidentifier():
            self.consume()
            return Symbol(input)
        return None

    def parse_value(self):
        # value: num | '(' expr ')' | sym
        input = self.peek()

        if type(input) in [int, float]:
            self.consume()
            return Value(input)

        if input == "(":
            self.consume()
            sub_expr = self.parse_expr()

            if self.peek() != ")":
                raise ValueError("expect ) after (")

            self.consume()
            return sub_expr

        return self.parse_symbol()


if __name__ == "__main__":

    import re

    def tokenize(expr):
        tokens = re.findall(r"\d+\.?\d*|[a-zA-Z_]\w*|[(),+\-*/]", expr)
        return [float(t) if "." in t else int(t) if t.isdigit() else t for t in tokens]

    var1 = 1
    var2 = 2
    var3 = 3

    def mymin(*a):
        return min(*a)

    def mymax(*a):
        return max(*a)

    def get_myfunc(a):
        if a == 1:
            return mymin
        else:
            return mymax

    def get_get_myfunc():
        return get_myfunc

    ps = Parser(tokenize("get_get_myfunc()(mymin(1, var2))(1,2)"))
    v = ps.parse_expr()
    print(v.eval())

    test_cases = [
        "42 + (get_myfunc(var1))(1, 2, mymin(1, (mymax)(1, 2+1*3)) * 10)",
        "1.5 + (get_myfunc(1))(1, 2)",
        "1 + 2",
        "5 - 2",
        "3 * 4",
        "8 / 2",
        "-2",
        "+2",
        "2 + 3 * 4",
        "(2 + 3) * 4",
        "8 - 3 - 1",
        "(1) + 2 * ((1 + 3)) + 4 * 5 + 6",
        "8 - 3 - (1)",
        "8 / 2 / (2)",
        "-(1 + 2)",
        "2 * -(3 + 4)",
        "2 * -3",
    ]

    for test in test_cases:
        assert Parser(tokenize(test)).parse_expr().eval() == eval(
            test
        ), f"{test}, expected: {eval(test)} got: {Parser(tokenize(test)).parse_expr().eval()}"
