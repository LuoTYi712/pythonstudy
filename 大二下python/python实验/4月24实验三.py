def create_morse_code_dict():
    morse_code_dict = {
        'A': '.-', 'B': '-...', 'C': '-.-.', 'D': '-..', 'E': '.', 'F': '..-.',
        'G': '--.', 'H': '....', 'I': '..', 'J': '.---', 'K': '-.-', 'L': '.-..',
        'M': '--', 'N': '-.', 'O': '---', 'P': '.--.', 'Q': '--.-', 'R': '.-.',
        'S': '...', 'T': '-', 'U': '..-', 'V': '...-', 'W': '.--', 'X': '-..-',
        'Y': '-.--', 'Z': '--..',
        '0': '-----', '1': '.----', '2': '..---', '3': '...--', '4': '....-',
        '5': '.....', '6': '-....', '7': '--...', '8': '---..', '9': '----.',
        ' ': '/'  # 空格用斜杠表示单词分隔
    }
    return morse_code_dict
def translate_to_morse(text, morse_code_dict):
    morse_code = []
    for char in text.upper():  # 转换为大写以匹配字典键
        if char in morse_code_dict:
            morse_code.append(morse_code_dict[char])
        else:
            morse_code.append('?')  # 用问号表示未知字符
    return ' '.join(morse_code)  # 用空格分隔每个字符的莫尔斯电码
def main():
    morse_code_dict = create_morse_code_dict()
    english_text = input("请输入一段英文文本：")
    morse_text = translate_to_morse(english_text, morse_code_dict)
    print("翻译后的莫尔斯电码为：", morse_text)
if __name__ == "__main__":
    main()