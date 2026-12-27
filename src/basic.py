TT_TEXT = "TT_TEXT"              # Plain text
TT_LBRACE = "TT_LBRACE"          # {
TT_RBRACE = "TT_RBRACE"          # }
TT_IDENTIFIER = "TT_IDENTIFIER"  # e.g. topic, style


class Token:
    def __init__(self, type_, value=None):
        self.type = type_
        self.value = value

    def __repr__(self):
        if self.value is not None:
            return f"{self.type}:{self.value}"
        return f"{self.type}"


class Error:
    def __init__(self, err_name, details):
        self.err_name = err_name
        self.details = details

    def as_string(self):
        return f"{self.err_name}: {self.details}"


class Lexer:
    def __init__(self, text):
        self.text = text
        self.pos = -1
        self.curr_char = None
        self.advance()

    def advance(self):
        self.pos += 1
        self.curr_char = self.text[self.pos] if self.pos < len(self.text) else None

    def tokenize(self):
        tokens = []
        while self.curr_char is not None:
            if self.curr_char == "{":
                tokens.append(Token(TT_LBRACE, "{"))
                self.advance()
                identifier, err = self.make_identifier()
                if err:
                    return [], err
                tokens.append(Token(TT_IDENTIFIER, identifier))
                if self.curr_char == "}":
                    tokens.append(Token(TT_RBRACE, "}"))
                    self.advance()
                else:
                    return [], Error("Syntax Error", "Missing closing brace '}'")
            elif self.curr_char == "}":
                tokens.append(Token(TT_RBRACE, "}"))
                self.advance()
            else:
                text_value = self.make_text()
                if text_value:
                    tokens.append(Token(TT_TEXT, text_value))
        return tokens, None

    def make_text(self):
        text_val = ""
        while self.curr_char is not None and self.curr_char not in ("{", "}"):
            text_val += self.curr_char
            self.advance()
        return text_val.strip() if text_val.strip() else None

    def make_identifier(self):
        identifier = ""
        while self.curr_char is not None and self.curr_char not in ("}", "{"):
            if self.curr_char.isspace():
                return "", Error(
                    "Syntax Error",
                    f"Unexpected whitespace inside placeholder '{{{identifier} ...'",
                )
            identifier += self.curr_char
            self.advance()

        if not identifier:
            if self.curr_char == "}":
                return "", Error("Syntax Error", "Empty placeholder '{}' is not allowed")
            return "", Error("Syntax Error", "Missing closing brace '}'")

        if self.curr_char == "{":
            return "", Error("Syntax Error", "Nested '{' inside placeholder is not allowed")

        return identifier, None


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.placeholders = []

    def parse(self):
        brace_stack = []
        for tok in self.tokens:
            if tok.type == TT_LBRACE:
                brace_stack.append("{")
            elif tok.type == TT_RBRACE:
                if not brace_stack:
                    return Error("Parsing Error", "Unexpected '}' found")
                brace_stack.pop()
            elif tok.type == TT_IDENTIFIER:
                self.placeholders.append(tok.value)
        if brace_stack:
            return Error("Parsing Error", "Unclosed '{' found")
        return None


def run(text):
    lexer = Lexer(text)
    tokens, err = lexer.tokenize()
    if err:
        return [], err

    parser = Parser(tokens)
    err = parser.parse()
    if err:
        return [], err

    return tokens, None
