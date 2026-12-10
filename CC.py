
'''
FINAL PROJECT CYPHER: TO BE IMPORTED INTO THE PROJECT GUI
'''

def encrypt_or_decrypt(info, command):
    output = ""
    text = []
    if command == 'encrypt':
        for char in info:
            new_char = chr(ord(char) - 3)
            text.append(new_char)
        joined = ''.join(text)

        output = f"Ecrypted Data:\n\n{joined}"

    elif command == 'decrypt':
        for char in info:
            new_char = chr(ord(char) + 3)
            text.append(new_char)
        joined = ''.join(text)

        output = f"Decrypted Data:\n\n{joined}"

    return output
