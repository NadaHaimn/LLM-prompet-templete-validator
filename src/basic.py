TT_TEXT = 'TT_TEXT'        # نص عادي
TT_LBRACE = 'TT_LBRACE'    # {
TT_RBRACE = 'TT_RBRACE'    # }
TT_IDENTIFIER = 'TT_IDENTIFIER'  # زي topic أو style


class Token:
    def __init__(self, type_, value=None):
        self.type = type_
        self.value = value
    
    def __repr__(self):
        if self.value: return f'{self.type}:{self.value}'
        return f'{self.type}'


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
            if self.curr_char == '{':
                tokens.append(Token(TT_LBRACE))
                self.advance()
                identifier = self.make_identifier()
                tokens.append(Token(TT_IDENTIFIER, identifier))
                if self.curr_char == '}':
                    tokens.append(Token(TT_RBRACE))
                    self.advance()
                else:
                    return [], Error("Syntax Error", "Missing closing brace '}'")
            else:
                text_value = self.make_text()
                if text_value:
                    tokens.append(Token(TT_TEXT, text_value))
        return tokens, None

    def make_text(self):
        text_val = ''
        while self.curr_char is not None and self.curr_char != '{':
            text_val += self.curr_char
            self.advance()
        return text_val.strip() if text_val else None

    def make_identifier(self):
        identifier = ''
        self.advance()  # skip '{'
        while self.curr_char is not None and self.curr_char not in ['}', ' ']:
            identifier += self.curr_char
            self.advance()
        return identifier.strip()


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.placeholders = []

    def parse(self):
        brace_stack = []
        for tok in self.tokens:
            if tok.type == TT_LBRACE:
                brace_stack.append('{')
            elif tok.type == TT_RBRACE:
                if not brace_stack:
                    return Error("Parsing Error", "Unexpected '}' found")
                brace_stack.pop()
            elif tok.type == TT_IDENTIFIER:
                self.placeholders.append(tok.value)
        if brace_stack:
            return Error("Parsing Error", "Unclosed '{' found")
        return None


class Error:
    def __init__(self, err_name, details):
        self.err_name = err_name
        self.details = details

    def as_string(self):
        return f'{self.err_name}: {self.details}'


def run(text):
    lexer = Lexer(text)
    tokens, err = lexer.tokenize()
    if err: return [], err

    parser = Parser(tokens)
    err = parser.parse()
    if err: return [], err

    return tokens, None
