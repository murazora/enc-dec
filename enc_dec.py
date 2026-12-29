"""Reversible text transformation for practice, not for protecting secrets."""

import secrets


# Preserve the original module-level status for existing callers. New callers
# should use the exceptions from mainc instead of a shared status variable.
error_code = 0xffffff
error_grid = {
    0: "成功",
    0x000001: "密钥自动生成错误",
    0x000002: "密钥格式错误",
    0x000003: "未能正确识别明/密文",
    0x000004: "字符加/解密错误",
    0xffffff: "未知错误",
}


def _shift_char(char, offset):
    # Rotate over Unicode scalar values only. Leave out the surrogate range
    # so the result can be saved as UTF-8, including at either boundary.
    point = ord(char)
    if 0xD800 <= point < 0xE000:
        raise ValueError("text contains an unpaired surrogate")
    if point >= 0xE000:
        point -= 0x800
    point = (point + offset) % (0x110000 - 0x800)
    if point >= 0xD800:
        point += 0x800
    return chr(point)


def _shift(text, seed):
    direction = -1 if seed < 0 else 1
    offsets = [direction * int(digit) for digit in str(abs(seed))]
    return "".join(
        _shift_char(char, offsets[index % len(offsets)])
        for index, char in enumerate(text)
    )


class enc_dec:
    def __init__(self):
        self.seed = None
        self.text = None
        self.enc = "1"
        self.dec = "2"

    def mainc(self, stat, text, seed=None):
        """Transform text ('1') or restore it ('2') with the same signed seed."""
        global error_code

        error_code = 0x000003
        if stat not in (self.enc, self.dec):
            raise ValueError("stat must be '1' or '2'")
        if not isinstance(text, str):
            raise TypeError("text must be a string")

        if stat == self.enc and seed is None:
            self.seed = self.AutoSummonSeed()
        else:
            error_code = 0x000002
            if isinstance(seed, bool) or not isinstance(seed, (int, str)):
                raise TypeError("seed must be an integer or a decimal string")
            self.seed = int(seed)

        self.text = text
        if stat == self.enc:
            self.public_text = text
            return self.Encryption()
        self.private_text = text
        return self.Decrypt()

    def AutoSummonSeed(self) -> int:
        global error_code
        error_code = 0x000001
        seed = secrets.randbelow(2**96 - 1) + 1
        error_code = 0
        return seed

    def Encryption(self) -> str:
        global error_code
        error_code = 0x000004
        self.private_text = _shift(self.public_text, self.seed)[::-1]
        error_code = 0
        return self.private_text

    def Decrypt(self) -> str:
        global error_code
        error_code = 0x000004
        self.public_text = _shift(self.private_text[::-1], -self.seed)
        error_code = 0
        return self.public_text
