import basic

while True:
    text = input('Prompt>> ')
    tokens, err = basic.run(text)
    if err:
        print(err.as_string())
    else:
        print(tokens)

