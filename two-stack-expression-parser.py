# Its called Dijkstra’s Shunting Yard Algorithm
# a two-stack expression parser


class Node:
    def eval(self):
        raise NotImplemented

    def priority(self):
        return NotImplemented

    def op_type(self):
        return NotImplemented


class OpType:
    Binary = 1
    Unary = 2
    Parenthese = 3


class OpenParenthese(Node):
    def op_type(self):
        return OpType.Parenthese


class Value(Node):
    def __init__(self, value):
        self.value = value

    def eval(self):
        return self.value

    def __repr__(self):
        return f"Value ${self.value}"


class BinaryNode(Node):
    def set_operands(self, left_opr, right_opr):
        self.left_opr = left_opr
        self.right_opr = right_opr

    def op_type(self):
        return OpType.Binary


class UnaryOp(Node):
    def set_operands(self, opr):
        self.opr = opr

    def op_type(self):
        return OpType.Unary


class Add(BinaryNode):
    def eval(self):
        return self.left_opr.eval() + self.right_opr.eval()

    def priority(self):
        return 1


class Sub(BinaryNode):
    def eval(self):
        return self.left_opr.eval() - self.right_opr.eval()

    def priority(self):
        return 1


class Mul(BinaryNode):
    def eval(self):
        return self.left_opr.eval() * self.right_opr.eval()

    def priority(self):
        return 2


class Div(BinaryNode):
    def eval(self):
        return self.left_opr.eval() / self.right_opr.eval()

    def priority(self):
        return 2


class Negate(UnaryOp):
    def eval(self):
        return -self.opr.eval()

    def priority(self):
        return 3


class Positive(UnaryOp):
    def eval(self):
        return self.opr.eval()

    def priority(self):
        return 2


def evaluate(inputs_):
    operators_stk = []
    operands_stk = []
    last_is_value = False

    for e in inputs_:
        is_value = False
        if type(e) in [float, int]:
            v = Value(e)
            is_value = True

        if e == ")":
            while operators_stk and operators_stk[-1].op_type() != OpType.Parenthese:
                t = operators_stk.pop()
                right = operands_stk.pop()
                left = operands_stk.pop()
                t.set_operands(left, right)
                operands_stk.append(t)

            # pop the open parenthese
            operators_stk.pop()

            # result of () is an value and it has to be treated as if its a new input(not in the operand stack yet)
            is_value = True
            e = operands_stk.pop()
            v = e

        if is_value:
            # drain the unary operators
            while operators_stk and operators_stk[-1].op_type() == OpType.Unary:
                t = operators_stk.pop()
                t.set_operands(v)
                v = t

            while len(operators_stk) > 1:
                t = operators_stk[-1]
                t2 = operators_stk[-2]

                if (
                    t.op_type() != OpType.Parenthese
                    and t2.op_type() != OpType.Parenthese
                    and t2.priority() >= t.priority()
                ):
                    right = operands_stk.pop()
                    left = operands_stk.pop()
                    t2.set_operands(left, right)
                    operands_stk.append(t2)
                    # consume the second top operator
                    operators_stk.pop()
                    operators_stk[-1] = t
                else:
                    break
            # we now put the new value into the stack, after handling operators, for the reason that it cannot be use in current loop(but it might combine with unary ops above).
            # why? cause it might belong to the first operator in the stack or operators after that, we don't know it until we see what comes after it.
            # technically, when the first operator has the highest precendence, we can consume it immediately, that is not how i implement it though.
            operands_stk.append(v)

        elif e == "(":
            operators_stk.append(OpenParenthese())

        else:
            if not last_is_value:
                if e == "+":
                    op = Positive()
                elif e == "-":
                    op = Negate()
            else:
                if e == "-":
                    op = Sub()
                elif e == "+":
                    op = Add()
                elif e == "*":
                    op = Mul()
                elif e == "/":
                    op = Div()
                else:
                    raise ValueError
            operators_stk.append(op)

        last_is_value = is_value
        # print(operands_stk, operators_stk)

    # drain the stack
    while operators_stk:
        t = operators_stk.pop()
        right = operands_stk.pop()
        left = operands_stk.pop()
        t.set_operands(left, right)
        operands_stk.append(t)

    return operands_stk


# testing utilities
import re


def tokenize(expr):
    tokens = re.findall(r"\d+\.?\d*|[()+*/-]|\S", expr)
    return [float(t) if "." in t else int(t) if t.isdigit() else t for t in tokens]


def calculate(expr):
    (node,) = evaluate(tokenize(expr))
    return node.eval()


test_cases = [
    "42",
    "1.5",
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

if __name__ == "__main__":
    for test in test_cases:
        assert calculate(test) == eval(
            test
        ), f"{test}, expected: {eval(test)} got: {calculate(test)}"
